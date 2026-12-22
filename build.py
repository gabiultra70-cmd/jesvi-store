import bz2, gzip, hashlib, io, lzma, pathlib, plistlib, subprocess, tarfile, datetime, email.utils, struct, zlib
P = pathlib.Path
out = P('public')
out.mkdir(exist_ok=True)
(out/'.nojekyll').touch()
def archive(files):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w',format=tarfile.USTAR_FORMAT) as tar:
        dirs = set()
        for path, data, mode in files:
            for parent in reversed(P(path).parents):
                # The rootless bootstrap owns these paths, which can be symlinks.
                if parent in dirs or str(parent) in ('var','var/jb'):
                    continue
                dirs.add(parent)
                directory = tarfile.TarInfo('./' if parent == P('.') else './'+str(parent)+'/')
                directory.type, directory.mode = tarfile.DIRTYPE, 0o755
                tar.addfile(directory)
            meta = tarfile.TarInfo('./'+path)
            meta.size, meta.mode = len(data), mode
            tar.addfile(meta,io.BytesIO(data))
    return lzma.compress(buf.getvalue(),preset=5)
def member(name, data):
    return f'{name+"/":<16}{0:<12}{0:<6}{0:<6}{"100644":<8}{len(data):<10}\x60\n'.encode()+data+b'\n'*(len(data)%2)
def icon(i,n):
    def chunk(t,d):
        return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    def pixel(x,y):
        r=(x*x+y*y)**0.5
        mark=[.61<r<.69 or (r<.65 and (abs(y)<.04 or abs(abs(x)-.32*(1-(y/.66)**2)**.5)<.035)),
              .56<r<.67 or (-.33<y<.04 and abs(x)<.045) or (0<x<.3 and abs(y-x*.6)<.055),
              abs(y)<.26 and abs(x)<.73 and (y>0 or abs((x+.1)%.2-.1)>.035)][i]
        return bytes([255]*3 if mark else [int(c*(.88-.10*y)) for c in [(24,145,250),(136,75,240),(0,164,130)][i]])
    raw=b''.join(b'\0'+b''.join(pixel(2*x/n-1,2*y/n-1) for x in range(n)) for y in range(n))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
(out/'CydiaIcon.png').write_bytes(icon(0,120))
idx=''
for i,(title,desc) in enumerate([('Web Check','Time an HTTPS request to example.com outside your browser.'),('Focus','A simple 25 minute focus timer.'),('Distance','Convert kilometres to miles and metres offline.')]):
    name='Jesvi'+title.replace(' ','')
    ident='io.github.gabiultra70cmd.'+name.lower()
    version='1.0.2'
    subprocess.run(['xcrun','--sdk','iphoneos','clang','-target','arm64-apple-ios15.0','-Os','-fobjc-arc',f'-DAPP={i}','App.m','-framework','Foundation','-framework','UIKit','-o',name],check=True)
    subprocess.run(['codesign','--force','--sign','-','--identifier',ident,name],check=True)
    subprocess.run(['codesign','--verify',name],check=True)
    info=dict(CFBundleName=name,CFBundleDisplayName=title,CFBundleIdentifier=ident,CFBundleExecutable=name,CFBundleVersion='1',CFBundleShortVersionString=version,CFBundlePackageType='APPL',CFBundleInfoDictionaryVersion='6.0',CFBundleSupportedPlatforms=['iPhoneOS'],UIDeviceFamily=[1],MinimumOSVersion='15.0',UILaunchScreen={},CFBundleIcons=dict(CFBundlePrimaryIcon=dict(CFBundleIconFiles=['Icon60'])),UISupportedInterfaceOrientations=['UIInterfaceOrientationPortrait'])
    root='var/jb/Applications/'+name+'.app/'
    files=[(root+name,P(name).read_bytes(),0o755),(root+'Info.plist',plistlib.dumps(info),0o644)]
    for scale in [2,3]:
        files.append((root+f'Icon60@{scale}x.png',icon(i,60*scale),0o644))
    control=f'''Package: {ident}
Name: Jesvi {title}
Architecture: iphoneos-arm64
Version: {version}
Section: Applications
Maintainer: Jesvi Store <319070123+gabiultra70-cmd@users.noreply.github.com>
Author: Jesvi Store
Description: {desc}
Installed-Size: {sum((len(data)+1023)//1024 for _,data,_ in files)}
'''
    deb=b'!<arch>\n'+member('debian-binary',b'2.0\n')+member('control.tar.xz',archive([('control',control.encode(),0o644)]))+member('data.tar.xz',archive(files))
    filename=f'{ident}_{version}_iphoneos-arm64.deb'
    (out/filename).write_bytes(deb)
    idx+=control+f'Filename: {filename}\nSize: {len(deb)}\nSHA256: {hashlib.sha256(deb).hexdigest()}\nSHA512: {hashlib.sha512(deb).hexdigest()}\n\n'
ident='local.jesvi.z3s.statusbar14pro'
version='1.0.1'
control=f'''Package: {ident}
Name: Jesvi 14 Pro Status Bar
Architecture: iphoneos-arm64
Version: {version}
Section: Tweaks
Maintainer: Jesvi Store <319070123+gabiultra70-cmd@users.noreply.github.com>
Author: Jesvi Store
Installed-Size: 8
Description: iPhone 14 Pro layout for Jesvi iOS on the S20 Ultra with island=1.
 Respring after installing or removing. Protects existing manual presets.
'''
guard=b'''#!/var/jb/bin/sh
set -eu
if [ "$1" = install ] && [ -z "${2:-}" ]; then
    for path in /var/jb/etc/redwood-island.conf /var/jb/etc/redwood-statusbar.conf; do
        if [ -e "$path" ] || [ -L "$path" ]; then
            echo "Existing preset at $path. Back up and move it before installing." >&2
            exit 1
        fi
    done
fi
exit 0
'''
files=[('var/jb/etc/redwood-island.conf',b'y=5 w=125 h=36.667 lh=0 lw=0\n',0o644),
       ('var/jb/etc/redwood-statusbar.conf',b'lead=0 trail=0 notch=125 cut=0 icons=1 bolt=1\n',0o644)]
deb=b'!<arch>\n'+member('debian-binary',b'2.0\n')+member('control.tar.xz',archive([('control',control.encode(),0o644),('preinst',guard,0o755)]))+member('data.tar.xz',archive(files))
filename=f'{ident}_{version}_iphoneos-arm64.deb'
(out/filename).write_bytes(deb)
idx+=control+f'Filename: {filename}\nSize: {len(deb)}\nSHA256: {hashlib.sha256(deb).hexdigest()}\nSHA512: {hashlib.sha512(deb).hexdigest()}\n\n'
raw=idx.encode()
release='Origin: Jesvi Store\nLabel: Jesvi Store\nSuite: stable\nVersion: 1.0\nCodename: ios\nArchitectures: iphoneos-arm64\nComponents: main\nDescription: Standalone Jesvi utilities\nDate: '+email.utils.formatdate(usegmt=True)+'\nSHA256:\n'
for ext,data in [('',raw),('.gz',gzip.compress(raw)),('.bz2',bz2.compress(raw)),('.xz',lzma.compress(raw))]:
    file='Packages'+ext
    (out/file).write_bytes(data)
    release+=f' {hashlib.sha256(data).hexdigest()} {len(data)} {file}\n'
(out/'Release').write_text(release)
(out/'index.html').write_text('<meta name="viewport" content="width=device-width"><title>Jesvi Store</title><body style="font:18px system-ui;margin:10%;color:#18355b"><h1>Jesvi Store</h1><p>Web Check · Focus · Distance · 14 Pro Status Bar</p><a href="sileo://source/https://gabiultra70-cmd.github.io/jesvi-store/">Add to Sileo</a></body>')
