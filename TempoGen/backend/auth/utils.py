from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["bcrypt_sha256"],
    deprecated="auto"
)

def hash_password(password: str) -> str:
    password = str(password).strip()   # remove hidden spaces
    password = password[:72]           # limit length for bcrypt
    return pwd_context.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    password = str(password).strip()
    password = password[:72]
    return pwd_context.verify(password, hashed)