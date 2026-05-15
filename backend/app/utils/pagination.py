def paginate(page: int, size: int) -> tuple[int, int]:
    offset = (page - 1) * size
    return offset, size
