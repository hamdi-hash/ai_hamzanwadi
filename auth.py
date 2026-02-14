import bcrypt
from database import create_user, get_user

# REGISTER
def register(username, password):

    # hash -> bytes
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

    # SIMPAN SEBAGAI STRING (WAJIB)
    hashed_str = hashed.decode()

    return create_user(username, hashed_str)


# LOGIN
def login(username, password):
    user = get_user(username)

    if not user:
        return False

    stored_hash = user[2].encode()  # convert balik ke bytes

    return bcrypt.checkpw(password.encode(), stored_hash)
