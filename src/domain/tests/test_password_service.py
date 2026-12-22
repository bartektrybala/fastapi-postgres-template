import pytest

from src.domain.password_service import PasswordService


@pytest.mark.live
class TestPasswordService:
    def test_hash_password(self):
        # given
        service = PasswordService()
        plain_password = "SecurePassword123!"

        # when
        hash_one = service.hash(plain_password)
        hash_two = service.hash(plain_password)

        # then
        assert hash_one != plain_password
        assert hash_two != plain_password
        assert hash_one != hash_two

    def test_verify_password(self):
        # given
        service = PasswordService()
        plain_password = "SecurePassword123!"
        wrong_password = "WrongPassword456!"

        # when
        hashed_password = service.hash(plain_password)

        # then
        assert service.verify(plain_password, hashed_password) is True
        assert service.verify(wrong_password, hashed_password) is False

    def test_verify_unicode_password(self):
        # given
        service = PasswordService()
        plain_password = "HasłoZŻółtymiZnakami!😊"

        # when
        hashed = service.hash(plain_password)

        # then
        assert service.verify(plain_password, hashed) is True

    def test_password_exceeds_bcrypt_limit(self):
        # given
        service = PasswordService()
        long_password = "a" * 73

        # when / then
        with pytest.raises(ValueError):
            service.hash(long_password)

    def test_verify_with_invalid_hash_format(self):
        # given
        service = PasswordService()
        plain_password = "SecurePassword123!"
        invalid_hash = "not-a-bcrypt-hash"

        # when / then
        with pytest.raises(ValueError):
            service.verify(plain_password, invalid_hash)

    def test_hash_and_verify_empty_password(self):
        # given
        service = PasswordService()
        plain_password = ""

        # when
        hashed = service.hash(plain_password)

        # then
        assert service.verify(plain_password, hashed) is True
