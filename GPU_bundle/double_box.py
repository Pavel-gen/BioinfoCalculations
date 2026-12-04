import sys

# Удваиваем вектор бокса по оси X (ось двойной спирали) и сдвигаем координаты,
# чтобы ДНК осталась в центре. Работает с .gro
path = sys.argv[1]
lines = open(path).read().splitlines()
box = [float(x) for x in lines[-1].split()]
x, y, z = box[0], box[1], box[2]
lines[-1] = f"{2*x:12.5f}{y:12.5f}{z:12.5f}"
# сдвиг координат на x/2, чтобы молекула осталась в центре нового бокса
shift = x / 2.0
for i in range(2, len(lines) - 1):
    l = lines[i]
    try:
        px = float(l[20:28]) + shift
        py = float(l[28:36])
        pz = float(l[36:44])
        lines[i] = l[:20] + f"{px:8.3f}{py:8.3f}{pz:8.3f}" + l[44:]
    except ValueError:
        pass
open(path, "w").write("\n".join(lines) + "\n")
print(f"box x: {x:.3f} -> {2*x:.3f} nm, сдвиг координат на {shift:.3f} нм")
