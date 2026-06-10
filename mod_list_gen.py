import argparse

from mrpack_utils import *

def print_mod_info(mod_info: ModInfo):
    print(f'[{mod_info.title}]({mod_info.url})')
    desc_quote = '\n'.join(
        f'> {line}' for line in mod_info.description.split('\n'))
    print(f'{desc_quote}\r\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='List mods from a .mrpack file')
    parser.add_argument('mrpack', help='.mrpack file to use')
    args = parser.parse_args()

    mod_infos = extract_mrpack_mods(args.mrpack)

    print('# Modlist')
    for mod_info in mod_infos:
        if not mod_info.is_server_only():
            print_mod_info(mod_info)
    print()
    print("## Server-side")
    for mod_info in mod_infos:
        if mod_info.is_server_only():
            print_mod_info(mod_info)
