import attr

from src.tests.consts import HASH_OF_PLAIN_PASSWORD


@attr.s
class IdlePasswordService:
    def hash(self, plain_password: str) -> str:
        return HASH_OF_PLAIN_PASSWORD

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        return (
            plain_password == "password" and hashed_password == HASH_OF_PLAIN_PASSWORD
        )
