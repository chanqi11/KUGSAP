from database.mongodb import users_collection
from security.hash_utils import generate_hash


def create_user(username, password, role):
    hashed_password = generate_hash(password)

    existing_user = users_collection.find_one({"username": username})

    if existing_user:
        users_collection.update_one(
            {"username": username},
            {"$set": {"password": hashed_password, "role": role}}
        )
        print(f"{username} updated with role: {role}")
    else:
        users_collection.insert_one({
            "username": username,
            "password": hashed_password,
            "role": role
        })
        print(f"{username} created with role: {role}")


if __name__ == "__main__":
    create_user("doctor1", "12345", "doctor")
    create_user("analyst1", "1234", "analyst")