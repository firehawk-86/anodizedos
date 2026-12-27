import subprocess,sys
r=subprocess.run(['magick',sys.argv[1],'-crop','960x528+0+0','+repage','-depth','8','rgb:-'],capture_output=True).stdout
print('want                  d02020 e09060 20a020 2040d0 ffffff 202020')
for i,n in enumerate('png gif jpeg420 jpegprog webp webpalpha avif420 avif444 h264 vp9 av1'.split()):
    print('%-20s '%n,*[r[((i*48+24)*960+x*160+80)*3:][:3].hex() for x in range(6)])
