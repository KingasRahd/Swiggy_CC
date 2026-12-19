
import base64
import mimetypes

image_path = "Data/images/2.jpg"

# Detect image format
mime_type, _ = mimetypes.guess_type(image_path)

# Convert image into Base64
with open(image_path, "rb") as image_file:
    encoded = base64.b64encode(
        image_file.read()
    ).decode("utf-8")

# Create data URI
data_uri = f"data:{mime_type};base64,{encoded}"

# Save to text file
with open("image_base64.txt", "w") as f:
    f.write(data_uri)

print("Conversion complete!")
