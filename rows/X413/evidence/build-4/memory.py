from tests.memory_budget import HEAVY, GUARDED
for group in (HEAVY, GUARDED):
    print('Measured increases in MiB' if group is HEAVY else 'Guard estimates in MiB')
    files = {}
    for key, value in group.items():
        name = key.split('::')[0]
        files[name] = max(value, files.get(name, 0))
    for key, value in sorted(files.items(), key=lambda item:-item[1]):
        print(value, key)
