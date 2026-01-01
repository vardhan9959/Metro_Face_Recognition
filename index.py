from pymongo import MongoClient
from PIL import Image
import io

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")  # Replace with your connection string if necessary
db = client['Company']  # Use your database name

# Function to insert a single user with an image
def insert_user_with_image(name, age, email, image_path):
    # Open the image file and read it into binary format
    with open(image_path, 'rb') as image_file:
        image_data = image_file.read()  # Read the image as binary data
    
    # Insert user document with the image data
    db.users.insert_one({
        "name": name,
        "age": age,
        "email": email,
        "image": image_data  # Store the binary data of the image
    })

# Insert a single document with an image
insert_user_with_image("Alice", 30, "alice@example.com", r"C:\Users\goudv\OneDrive\Pictures\Camera imports\2024-07-12\1000200715.jpg")

# Insert multiple documents with images (assuming you have corresponding images)
def insert_multiple_users_with_images(users):
    for user in users:
        insert_user_with_image(user['name'], user['age'], user['email'], user['image_path'])

users = [
    {"name": "Bob", "age": 25, "email": "bob@example.com", "image_path": "C:\\Users\\goudv\\OneDrive\\Pictures\\Camera imports\\2024-07-12\\1000200703.jpg"},
    {"name": "Charlie", "age": 35, "email": "charlie@example.com", "image_path": "C:\\Users\\goudv\\OneDrive\\Pictures\\Camera imports\\2024-07-12\\1000200706.jpg"}
]

insert_multiple_users_with_images(users)

print("Documents inserted successfully!")