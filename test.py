import sys
sys.path.append(".")
from nodes.vision_node import analyze_photo

result = analyze_photo("test_shirt.jpg")
print(result)