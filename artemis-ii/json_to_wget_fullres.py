import json

# Load the image collection data
file_path = 'artemis_ii_orion_2026.json'

with open(file_path, 'r') as f:
    data = json.load(f)

# Extract hrefs for original resolution files
# These are identified by the 'rel': 'canonical' attribute
original_links = []

for item in data.get('collection', {}).get('items', []):
    title = item['data'][0].get('title', 'Unknown Title')
    for link in item.get('links', []):
        if link.get('rel') == 'canonical':
            original_links.append({
                'title': title,
                'href': link.get('href')
            })

# Print the results
for entry in original_links:
    print(f"wget {entry['href']}")