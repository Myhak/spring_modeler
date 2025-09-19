import numpy as np
import plotly.graph_objects as go

def generate_spring_mesh(D, d, n, p, resolution_t=200, resolution_phi=20):
    """
    Генерирует вершины и грани (полигональную сетку) для 3D-модели пружины.
    
    Параметры:
        D: средний диаметр пружины (мм)
        d: диаметр проволоки (мм)
        n: количество рабочих витков
        p: шаг витка (мм)
        resolution_t: количество точек по длине винтовой линии
        resolution_phi: количество точек по окружности сечения проволоки
    
    Возвращает:
        vertices: массив вершин (Nx3)
        faces: массив граней (Mx3), индексы вершин для треугольников
    """
    r = d / 2  # радиус проволоки
    t = np.linspace(0, n * 2 * np.pi, resolution_t)
    phi = np.linspace(0, 2 * np.pi, resolution_phi)
    T, PHI = np.meshgrid(t, phi)
    T = T.flatten()
    PHI = PHI.flatten()

    # Центральная линия
    x_center = (D / 2) * np.cos(T)
    y_center = (D / 2) * np.sin(T)
    z_center = (p / (2 * np.pi)) * T

    # Касательный вектор
    dx_dt = -(D / 2) * np.sin(T)
    dy_dt = (D / 2) * np.cos(T)
    dz_dt = p / (2 * np.pi) * np.ones_like(T)
    
    tangent = np.stack([dx_dt, dy_dt, dz_dt], axis=1)
    tangent_norm = np.linalg.norm(tangent, axis=1, keepdims=True)
    tangent_unit = tangent / tangent_norm

    # Вспомогательный вектор для построения нормальной плоскости
    ref_vec = np.array([1.0, 0.0, 0.0])
    ref_vec = np.tile(ref_vec, (len(tangent_unit), 1))
    
    # Проверка на почти коллинеарность
    dot_product = np.abs(np.sum(tangent_unit * ref_vec, axis=1))
    mask = dot_product > 0.99
    ref_vec[mask] = np.array([0.0, 1.0, 0.0])

    # Первый перпендикулярный вектор
    u1 = np.cross(tangent_unit, ref_vec)
    u1_norm = np.linalg.norm(u1, axis=1, keepdims=True)
    u1_unit = u1 / u1_norm

    # Второй перпендикулярный вектор
    u2 = np.cross(tangent_unit, u1_unit)
    u2_norm = np.linalg.norm(u2, axis=1, keepdims=True)
    u2_unit = u2 / u2_norm

    # Генерация точек поверхности
    cos_phi = np.cos(PHI).reshape(-1, 1)
    sin_phi = np.sin(PHI).reshape(-1, 1)
    
    offset = r * (cos_phi * u1_unit + sin_phi * u2_unit)
    vertices = np.column_stack([x_center, y_center, z_center]) + offset

    # Генерация граней (треугольников)
    faces = []
    nt = resolution_t
    nphi = resolution_phi

    for i in range(nphi - 1):
        for j in range(nt - 1):
            idx00 = i * nt + j
            idx01 = i * nt + j + 1
            idx10 = (i + 1) * nt + j
            idx11 = (i + 1) * nt + j + 1

            faces.append([idx00, idx01, idx10])
            faces.append([idx01, idx11, idx10])

    faces = np.array(faces)

    return vertices, faces


def export_to_stl(vertices, faces, filename):
    """
    Экспортирует сетку в бинарный STL-файл.
    """
    with open(filename, 'wb') as f:
        # Заголовок (80 байт)
        f.write(b'\x00' * 80)
        # Количество треугольников (4 байта, uint32)
        f.write(np.uint32(len(faces)).tobytes())
        
        for face in faces:
            v0 = vertices[face[0]]
            v1 = vertices[face[1]]
            v2 = vertices[face[2]]
            
            edge1 = v1 - v0
            edge2 = v2 - v0
            normal = np.cross(edge1, edge2)
            normal_norm = np.linalg.norm(normal)
            if normal_norm > 0:
                normal = normal / normal_norm
            else:
                normal = np.array([0.0, 0.0, 1.0])
            
            f.write(np.float32(normal).tobytes())
            for idx in face:
                f.write(np.float32(vertices[idx]).tobytes())
            f.write(b'\x00\x00')
