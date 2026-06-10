import argparse

from mrpack_utils import *

def is_server_only(mod: ModInfo) -> bool:
    return mod.server == Compatibility.Required and mod.client == Compatibility.Unsupported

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
        if not is_server_only(mod_info):
            print_mod_info(mod_info)
    print()
    print("## Server-side")
    for mod_info in mod_infos:
        if is_server_only(mod_info):
            print_mod_info(mod_info)
