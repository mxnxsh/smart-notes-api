from app.utils.security import hash_password, verify_password

password = "hello12345"

hashed_password = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed_password)

print("Correct password:", verify_password(password, hashed_password))
print("Wrong password:", verify_password("wrong123", hashed_password))