"""Takes the Windows user name out of a saved Blender file: Blender keeps the path of the documents folder in it, and the file goes into git.
Called by the build scripts after saving. By hand: blender -b --factory-startup -P no_user_name.py -- FILE.blend"""
import io, os, re, sys


def clean(file):
    import zstandard      # comes with Blender
    user = os.path.basename(os.path.expanduser('~')).encode()
    with open(file, 'rb') as h: data = h.read()
    packed = data[:4] == b'\x28\xb5\x2f\xfd'
    if packed: data = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(data), read_across_frames=True).read()
    # the same length, or the file breaks
    data, count = re.subn(rb'(Users[\\/])' + re.escape(user) + rb'(?=[\\/\0])', lambda m: m.group(1) + b'x' * len(user), data, flags=re.I)
    if count:
        with open(file + '.tmp', 'wb') as h: h.write(zstandard.ZstdCompressor(level=9).compress(data) if packed else data)
        os.replace(file + '.tmp', file)
    print('NO USER NAME', os.path.basename(file), count, 'removed')


if __name__ == '__main__': clean(sys.argv[-1])
