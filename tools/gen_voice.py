# Builds ../voice.mp3 (Vietnamese voice + beeps sprite) and spr.json offsets.
# Needs macOS `say` with the Linh voice and ffmpeg. Run: python3 tools/gen_voice.py
import subprocess,wave,json,os,tempfile
P=[('n_sq','Xờ quát nông, vươn tay'),('n_pu','Chống đẩy nghiêng trên bàn'),('n_tw','Xoay eo chạm gối'),('n_gb','Nâng hông'),
('n_pn','Đấm thẳng, nhún gối'),('n_ss','Bước ngang, vươn tay'),('n_kb','Duỗi tay ra sau'),('n_op','Đẩy tay qua đầu'),
('n_sb','Nghiêng người sang bên'),('n_sc','Gập bụng đứng, kéo tay'),('n_cr','Gập bụng nằm, với tay về gối'),('n_bd','Duỗi tay chân đối diện'),
('n_w1','Xoay vai'),('n_w2','Xoay cánh tay'),('n_w3','Xoay hông'),('n_w4','Xoay hông chiều ngược lại'),('n_w5','Bước tại chỗ'),
('v1','Vòng một.'),('v2','Vòng hai.'),('v3','Vòng ba.'),('v4','Vòng bốn.'),('rest','Nghỉ. Tiếp theo,'),('ten','Còn mười giây'),('flip','Đổi chiều'),
('prep','Chuẩn bị. Mười giây nữa bắt đầu khởi động với xoay vai.'),('main','Xong khởi động. Chuẩn bị vào bài chính. Động tác một,'),
('fin','Nghỉ. Tiếp theo là phần đốt mỡ cuối. Làm nhanh hơn, vẫn giữ đúng tư thế.'),
('c5','Năm'),('c4','Bốn'),('c3','Ba'),('c2','Hai'),('c1','Một'),('cool','Thả lỏng, hít thở thật sâu.'),('done','Hoàn thành. Bạn làm tốt lắm.')]
B=[('b1',988,.35),('b2',740,.35),('tk',660,.15),('end',1047,.6)]
R=22050
here=os.path.dirname(os.path.abspath(__file__));tmp=tempfile.mkdtemp()
def run(*a): subprocess.run(a,check=True,capture_output=True)
for i,t in P:
    run('say','-v','Linh','-r','180','-o',f'{tmp}/{i}.aiff',t)
    run('ffmpeg','-y','-i',f'{tmp}/{i}.aiff','-af','silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,loudnorm=I=-14:TP=-1.5','-ar',str(R),'-ac','1',f'{tmp}/{i}.wav')
for i,f,d in B:
    run('ffmpeg','-y','-f','lavfi','-i',f'sine=frequency={f}:duration={d}','-af',f'afade=t=in:d=0.01,afade=t=out:st={d-0.12}:d=0.12,volume=0.55','-ar',str(R),'-ac','1',f'{tmp}/{i}.wav')
gap=b'\x00\x00'*int(R*.4);out=b'\x00\x00'*int(R*.6);spr={}
for i in [x[0] for x in B]+[x[0] for x in P]:
    w=wave.open(f'{tmp}/{i}.wav');fr=w.readframes(w.getnframes());w.close()
    s=len(out)/2/R;out+=fr;e=len(out)/2/R;spr[i]=[round(s,3),round(e+.05,3)];out+=gap
w=wave.open(f'{tmp}/all.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes(out);w.close()
run('ffmpeg','-y','-i',f'{tmp}/all.wav','-codec:a','libmp3lame','-b:a','64k','-ar',str(R),'-ac','1',os.path.join(here,'..','voice.mp3'))
json.dump(spr,open(os.path.join(here,'spr.json'),'w'),separators=(',',':'))
print('ok',round(len(out)/2/R,1),'s')
