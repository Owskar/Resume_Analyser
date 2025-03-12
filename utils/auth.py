import bcrypt
import jwt
from datetime import datetime, timedelta
from config import Config
from utils.database import get_db
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError


class Auth:
    @staticmethod
    def hash_password(password: str) -> str:
        """Hashes the user's password using bcrypt."""
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode()

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verifies the password against the hashed password."""
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )

    @staticmethod
    def create_token(user_id: int, username: str, role: str) -> str:
        """Creates a JWT token with the user's info and expiration time."""
        expires = datetime.utcnow() + timedelta(minutes=Config.TOKEN_EXPIRE_MINUTES)
        payload = {
            "user_id": user_id,
            "username": username,
            "role": role,
            "exp": expires,
        }
        try:
            token = jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")
            return token
        except Exception as e:
            raise ValueError(f"Token creation failed: {e}")

    @staticmethod
    def decode_token(token: str) -> dict:
        """Decodes the JWT token and returns the payload."""
        try:
            decoded = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
            return decoded
        except ExpiredSignatureError:
            raise ValueError("Token has expired")
        except InvalidTokenError:
            raise ValueError("Invalid token")

    @staticmethod
    def register_user(
        username: str, email: str, password: str, role: str = "user"
    ) -> bool:
        """Registers a new user in the database."""
        try:
            hashed_password = Auth.hash_password(password)
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """INSERT INTO users (username, email, password, role)
                       VALUES (?, ?, ?, ?)""",
                    (username, email, hashed_password, role),
                )
                conn.commit()
            return True
        except Exception as e:
            print(f"Error registering user: {e}")
            return False

    @staticmethod
    def verify_user(username: str, password: str):
        """Verifies the user's credentials and returns the role and token if valid."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, password, role FROM users WHERE username = ?",
                (username,),
            )
            user = cursor.fetchone()

            if user and Auth.verify_password(password, user["password"]):
                token = Auth.create_token(user["id"], user["username"], user["role"])
                return True, user["role"], token
        return False, None, None
