import argparse
import json
import re
import requests
import zipfile

temp_folder = './.tmp/'
index_file = 'modrinth.index.json'


def print_mod_info(mod_info):
    print(f'[{mod_info["title"]}]({mod_info["url"]})')
    desc_quote = '\n'.join(
        f'> {line}' for line in mod_info['description'].split('\n'))
    print(f'{desc_quote}\r\n')


def is_server_only(mod_info) -> bool:
    return mod_info['server'] == 'required' and mod_info['client'] == 'unsupported'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='List mods from a .mrpack file')
    parser.add_argument('mrpack', help='.mrpack file to use')
    args = parser.parse_args()

    mod_id_list = []

    print('>', args.mrpack, '<')
    with zipfile.ZipFile(args.mrpack) as archive:
        archive.extract(index_file, temp_folder)
    with open(temp_folder + index_file) as f:
        data = json.load(f)
        for mod_file in data['files']:
            path: str = mod_file['downloads'][0]
            match = re.search(
                r'https://cdn\.modrinth\.com/data/(\w+)/.*', path, flags=re.IGNORECASE)
            if match:
                mod_id_list.append(match.group(1))

    print(f"Asking modrinth...\n\n")
    uri = f'https://api.modrinth.com/v2/projects?ids={json.dumps(mod_id_list)}'
    response = requests.get(uri).json()

    mod_infos = []
    for mod_data in response:
        title: str = mod_data['title']
        url = f'https://modrinth.com/mod/{mod_data["slug"]}'
        mod_infos.append({
            'key': title.lstrip('[({'),
            'title': title,
            'server': mod_data['server_side'],
            'client': mod_data['client_side'],
            'url': url,
            'description': mod_data['description']
        })
    mod_infos.sort(key=lambda mod: mod['key'])

    print('# Modlist')
    for mod_info in mod_infos:
        if not is_server_only(mod_info):
            print_mod_info(mod_info)
    print()
    print("## Server-side")
    for mod_info in mod_infos:
        if is_server_only(mod_info):
            print_mod_info(mod_info)
