
# Lost & Found AR Tool

A desktop application built with Python to help users manage lost and found items.

## Features
- Add lost items with images
- Capture found items using a webcam
- Store data in SQLite
- View all lost and found items
- Simple AR camera view using OpenCV
- Modern GUI using ttkbootstrap

## Technologies Used
- Python
- Tkinter
- ttkbootstrap
- SQLite3
- OpenCV

## Installation

```bash
git clone https://github.com/yourusername/lost-and-found-ar-tool.git
cd lost-and-found-ar-tool
pip install opencv-python ttkbootstrap
python lost_and_found_prototype.py
```

## Project Structure

```
lost-and-found-ar-tool/
│── lost_and_found_prototype.py
│── images/
│── lost_found.db
│── README.md
│── requirements.txt
```

## Future Improvements
- Face/Object Recognition
- QR Code Support
- Cloud Database
- User Authentication
- Mobile App Version

## License
MIT License
````

### `requirements.txt`

```txt
opencv-python
ttkbootstrap
```

**Note:** Your uploaded code contains a syntax error in the SQLite table creation:

```python
name TEXT,q
```

The extra `q` should be removed:

```python
name TEXT,
```

Otherwise, the program will fail to run. 

