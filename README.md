
# 📸 SU-ExifHunt | Metadata Extractor

SU-ExifHunt is a fast and robust Python-based tool designed to extract **EXIF Metadata** hidden within image files. This tool is highly valuable for digital forensics, privacy reviews, and OSINT (Open-Source Intelligence) operations.

The tool supports various image formats, including **JPEG**, **PNG**, and **HEIC/HEIF**.

## ✨ Key Features

* **Broad Format Support:** Extracts data from standard JPEG and PNG files, and also supports the popular **HEIC/HEIF** format used by modern iPhones.
* **GPS Coordinate Decoding:** Decodes raw GPS data (Degrees/Minutes/Seconds) into accurate decimal coordinates (Latitude and Longitude).
* **Google Maps Link Generation:** Creates a direct Google Maps link using the decoded coordinates for easy location verification.
* **Crucial Data Extraction:** Retrieves essential details like the image capture time and date (`DateTime`), device manufacturer (`Make`), model (`Model`), and software used (`Software`).
* **Colored Terminal Output:** Uses colored output for enhanced readability in the terminal.

## ⚙️ Installation

To run this tool, you must have **Python 3** and the necessary libraries installed.

### Step 1: Clone the Repository

```bash
git clone [https://github.com/YourUsername/SU-ExifHunt.git](https://github.com/YourUsername/SU-ExifHunt.git)
cd SU-ExifHunt

