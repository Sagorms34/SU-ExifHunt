
#!/usr/bin/env python3
# SU-ExifHunt: EXIF Metadata Extractor

import argparse
import sys
import os
from PIL import Image
from PIL.ExifTags import TAGS
# HEIC/HEIF ফাইল সাপোর্ট যুক্ত করা হয়েছে
import pillow_heif
pillow_heif.register_heif_opener()

# --- TERMINAL COLOR CODES ---
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_banner():
    """Prints the SU-ExifHunt ASCII Art banner."""
    banner = f"""{Colors.CYAN}
      ███████╗██╗   ██╗ ██████╗ ███╗   ██╗██╗   ██╗ 
      ██╔════╝██║   ██║██╔═══██╗████╗  ██║██║   ██║ 
      ███████╗██║   ██║██║   ██║██╔██╗ ██║██║   ██║ 
      ╚════██║██║   ██║██║   ██║██║╚██╗██║██║   ██║ 
      ███████║╚██████╔╝╚██████╔╝██║ ╚████║╚██████╔╝ 
      ╚══════╝ ╚═════╝  ╚══════╝ ╚═╝  ╚═══╝ ╚═════╝ {Colors.ENDC}
        {Colors.YELLOW}{Colors.BOLD}S U - E X I F H U N T | Metadata Extractor v1.0{Colors.ENDC}
    """
    print(banner)

def decode_gps(exif_data):
    """Decodes raw GPS data into readable format (Latitude, Longitude)."""
    
    GPS_INFO_TAG = 34853
    
    # 1. Check if GPS data exists
    if not (GPS_INFO_TAG in exif_data and exif_data[GPS_INFO_TAG]):
        return None

    gps_info = exif_data[GPS_INFO_TAG]
    
    # Function to safely retrieve GPS components
    def get_gps_value(key):
        # Accessing nested data safely
        if isinstance(gps_info, dict):
            return gps_info.get(key)
        return None

    # Function to convert Degree/Minute/Second tuple (often as fractions) to Decimal Degrees
    def to_decimal(dms_tuple, ref):
        try:
            # dms_tuple is typically (degree, minute, second)
            d = dms_tuple[0][0] / dms_tuple[0][1] if isinstance(dms_tuple[0], tuple) and len(dms_tuple[0]) == 2 else dms_tuple[0]
            m = dms_tuple[1][0] / dms_tuple[1][1] if isinstance(dms_tuple[1], tuple) and len(dms_tuple[1]) == 2 else dms_tuple[1]
            s = dms_tuple[2][0] / dms_tuple[2][1] if isinstance(dms_tuple[2], tuple) and len(dms_tuple[2]) == 2 else dms_tuple[2]
            
            decimal = d + (m / 60.0) + (s / 3600.0)
            
            if ref in ('S', 'W'):
                decimal *= -1
            return decimal
        except Exception:
            return None

    try:
        # Get raw data for Latitude and Longitude
        lat_degrees = get_gps_value(2) # GPSLatitude
        lat_ref = get_gps_value(1)     # GPSLatitudeRef
        lon_degrees = get_gps_value(4) # GPSLongitude
        lon_ref = get_gps_value(3)     # GPSLongitudeRef
        
        if lat_degrees and lon_degrees and lat_ref and lon_ref:
            lat = to_decimal(lat_degrees, lat_ref)
            lon = to_decimal(lon_degrees, lon_ref)
            
            if lat is not None and lon is not None:
                return f"Lat: {lat_ref} {lat:.6f}, Lon: {lon_ref} {lon:.6f}"
        
        return None
    except Exception:
        return None


def extract_metadata(image_path):
    """Loads image and extracts EXIF metadata."""
    if not os.path.exists(image_path):
        print(f"{Colors.RED}[FATAL] Image Not Found:{Colors.ENDC} The file '{image_path}' does not exist.")
        sys.exit(1)
        
    print(f"\n{Colors.YELLOW}[*] Scanning: {Colors.ENDC}{image_path}")

    try:
        # Open the image file (Pillow now supports HEIC/HEIF thanks to the registered opener)
        img = Image.open(image_path)
        
        # Get raw EXIF data
        raw_exif = img.getexif()

        if not raw_exif:
            print(f"{Colors.RED}[-] No EXIF metadata found in this image.{Colors.ENDC}")
            return

        print(f"{Colors.GREEN}[+] EXIF Data Found!{Colors.ENDC}")
        print("-" * 50)
        
        # Dictionary to store readable tags
        exif_data = {}
        for tag_id, value in raw_exif.items():
            tag_name = TAGS.get(tag_id, tag_id)
            exif_data[tag_name] = value
        
        # Display extracted data
        found_data = False
        for tag, value in exif_data.items():
            # Filter out large or binary data for clean display
            if tag not in ('MakerNote', 'UserComment', 'GPSInfo', 'ColorSpace', 'ExifOffset', 'Thumbnail'):
                print(f"  {Colors.CYAN}{tag:<20}{Colors.ENDC}: {str(value).strip()}")
                found_data = True
        
        # Decode and display GPS Info separately
        gps_coords = decode_gps(raw_exif)
        if gps_coords:
            # Added Google Maps link capability for easy checking
            # Extracting numerical parts for the link
            try:
                lat_part = gps_coords.split(', ')[0].split(' ')[2]
                lon_part = gps_coords.split(', ')[1].split(' ')[2]
                
                maps_link = f"https://maps.google.com/?q={lat_part},{lon_part}"
                
                print(f"  {Colors.BOLD}{Colors.YELLOW}{'GPS Coordinates':<20}{Colors.ENDC}: {gps_coords}")
                print(f"  {Colors.BOLD}{'Maps Link':<20}{Colors.ENDC}: {Colors.GREEN}{maps_link}{Colors.ENDC}")
                found_data = True
            except IndexError:
                 print(f"  {Colors.BOLD}{Colors.YELLOW}{'GPS Coordinates':<20}{Colors.ENDC}: {gps_coords}")
                 print(f"  {Colors.RED}[-] Could not generate Maps Link.{Colors.ENDC}")
                 found_data = True

            
        if not found_data:
             print(f"{Colors.RED}[-] Only unreadable/filtered EXIF tags found.{Colors.ENDC}")

        print("-" * 50)
        
    except Exception as e:
        print(f"{Colors.RED}[FATAL] Error processing image: {e}{Colors.ENDC}")


def main():
    print_banner()
    
    parser = argparse.ArgumentParser(
        description="SU-ExifHunt: A Python tool to extract hidden EXIF metadata (GPS, Camera Model, Time) from images, supporting HEIC/HEIF.",
        usage=f"{sys.argv[0]} -i <image_path>"
    )
    parser.add_argument("-i", "--image", dest="image_path", help="Path to the target JPEG/PNG/HEIC image file.", required=True)
    
    args = parser.parse_args()

    extract_metadata(args.image_path)

if __name__ == "__main__":
    try:
        # Check for Pillow library presence (though pip install should cover this)
        if 'PIL' not in sys.modules:
            print(f"{Colors.RED}[FATAL] Missing Library: Pillow (PIL) is not installed. Run: pip install Pillow{Colors.ENDC}")
            sys.exit(1)
        
        main()
        
    except KeyboardInterrupt:
        print(f"\n{Colors.RED}[INTERRUPTED] Tool stopped by user.{Colors.ENDC}")
        sys.exit(0)

