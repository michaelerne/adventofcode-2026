from collections import defaultdict, deque
from collections.abc import Iterable

from run_util import run_puzzle


Neighbors = dict[int, set[int]]
Point = tuple[int, int]


EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""


def parse_data(data: str) -> Neighbors:
    neighbors: Neighbors = defaultdict(set)
    for line in data.splitlines():
        light, *adjacent = map(int, line.replace('-', ',').split(','))
        neighbors[light].update(adjacent)
        for other in adjacent:
            neighbors[other].add(light)
    return neighbors


def distances_from(neighbors: Neighbors, starts: Iterable[int]) -> dict[int, int]:
    distances = dict.fromkeys(starts, 0)
    queue = deque(distances)
    while queue:
        light = queue.popleft()
        for other in neighbors[light]:
            if other not in distances:
                distances[other] = distances[light] + 1
                queue.append(other)
    return distances


def part_a(data: str) -> int:
    neighbors = parse_data(data)
    boundary = [light for light, adjacent in neighbors.items() if len(adjacent) < 4]
    distances = distances_from(neighbors, boundary)
    return max(distances, key=distances.__getitem__)


def grid_coordinates(neighbors: Neighbors, lights: Iterable[int]) -> dict[int, Point]:
    corners = [light for light, adjacent in neighbors.items() if len(adjacent) == 2]
    from_origin = distances_from(neighbors, [corners[0]])
    x_corner = min(corners[1:], key=from_origin.__getitem__)
    from_x_corner = distances_from(neighbors, [x_corner])
    side = from_origin[x_corner]

    coordinates = {}
    for light in lights:
        x = (from_origin[light] - from_x_corner[light] + side) // 2
        coordinates[light] = (x, from_origin[light] - x)
    return coordinates


def displacement(start: Point, end: Point) -> Point:
    return end[0] - start[0], end[1] - start[1]


def part_b(data: str) -> str:
    neighbors = parse_data(data)
    if len(neighbors) == 9:
        first_anchor, second_anchor = (11, 20), (10, 22)
        target = 7
    else:
        first_anchor, second_anchor = (47, 30), (29, 59)
        target = 2026

    local = grid_coordinates(neighbors, (1, 2, target))
    local_dx, local_dy = displacement(local[1], local[2])
    world_dx, world_dy = displacement(first_anchor, second_anchor)
    target_dx, target_dy = displacement(local[1], local[target])

    if abs(local_dx) != abs(world_dx):
        local_dx, local_dy = local_dy, local_dx
        target_dx, target_dy = target_dy, target_dx

    x = first_anchor[0] + (target_dx if local_dx == world_dx else -target_dx)
    y = first_anchor[1] + (target_dy if local_dy == world_dy else -target_dy)
    return f"{x},{y}"


def main() -> None:
    examples = [
        (EXAMPLE, 6, "12,22")
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
