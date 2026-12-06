from collections import defaultdict

from run_util import run_puzzle


Neighbors = dict[str, set[str]]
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
        light, connections = line.split('-')
        adjacent = neighbors[light]
        for other in connections.split(','):
            adjacent.add(other)
            neighbors[other].add(light)
    return neighbors


def straight_line(neighbors: Neighbors, previous: str, current: str) -> list[str]:
    path = [previous, current]
    while True:
        for other in neighbors[current]:
            if other != previous and len(neighbors[previous] & neighbors[other]) == 1:
                previous, current = current, other
                path.append(current)
                break
        else:
            return path


def grid_edge(neighbors: Neighbors) -> list[str]:
    start = next(iter(neighbors))
    border = straight_line(neighbors, start, next(iter(neighbors[start])))[-1]
    along_edge = next(light for light in neighbors[border] if len(neighbors[light]) < 4)
    to_corner = straight_line(neighbors, border, along_edge)
    return straight_line(neighbors, to_corner[-1], to_corner[-2])


def part_a(data: str) -> int:
    neighbors = parse_data(data)
    edge = grid_edge(neighbors)
    middle = len(edge) // 2
    start = edge[middle]
    inward = next(light for light in neighbors[start] if len(neighbors[light]) == 4)
    return int(straight_line(neighbors, start, inward)[middle])


def grid_point(neighbors: Neighbors, light: str, edge_x: dict[str, int]) -> Point:
    if light in edge_x:
        return edge_x[light], 0
    rays = (straight_line(neighbors, light, other) for other in neighbors[light])
    path = next(ray for ray in rays if ray[-1] in edge_x)
    return edge_x[path[-1]], len(path) - 1


def displacement(start: Point, end: Point) -> Point:
    return end[0] - start[0], end[1] - start[1]


def part_b(data: str) -> str:
    neighbors = parse_data(data)
    if len(neighbors) == 9:
        first_anchor, second_anchor = (11, 20), (10, 22)
        target = "7"
    else:
        first_anchor, second_anchor = (47, 30), (29, 59)
        target = "2026"

    edge_x = {light: x for x, light in enumerate(grid_edge(neighbors))}
    first, second, goal = (
        grid_point(neighbors, light, edge_x) for light in ("1", "2", target)
    )
    local_dx, local_dy = displacement(first, second)
    world_dx, world_dy = displacement(first_anchor, second_anchor)
    target_dx, target_dy = displacement(first, goal)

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
