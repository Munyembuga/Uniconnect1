import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    STUDENT = "student"
