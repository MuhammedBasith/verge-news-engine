import xml.etree.ElementTree as ET
import json


with open('input.txt', 'r', encoding='utf-8') as file:
    xml_data = file.read()

# Parse XML
ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9',
      'image': 'http://www.google.com/schemas/sitemap-image/1.1'}
root = ET.fromstring(xml_data)

# Extract URLs
urls = []
count = 0

for url in root.findall('ns:url', ns):
    if count < 60:
        loc = url.find('ns:loc', ns).text if url.find('ns:loc', ns) is not None else None
        lastmod = url.find('ns:lastmod', ns).text if url.find('ns:lastmod', ns) is not None else None
        image_loc = url.find('image:image/image:loc', ns).text if url.find('image:image/image:loc', ns) is not None else None
        urls.append({
            "link": loc,
            "lastmod": lastmod,
            "image": image_loc
        })
        count += 1

# Convert to JSON
print(urls[0]['link'])
json_output = json.dumps(urls, indent=2)

print(len(urls))
with open("output.json", "w", encoding="utf-8") as f:
    json.dump(urls, f, indent=2, ensure_ascii=False)
