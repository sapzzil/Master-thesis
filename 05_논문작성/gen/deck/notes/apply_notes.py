import sys, importlib.util
from pptx import Presentation
spec=importlib.util.spec_from_file_location('script', sys.argv[3]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p=Presentation(sys.argv[1])
assert len(p.slides)==21
for i,s in enumerate(p.slides,1):
    tf=s.notes_slide.notes_text_frame
    old=tf.text.strip()
    new="■ 대본\n"+m.S[i]
    if old: new+="\n\n■ 근거 메모(물으시면)\n"+old
    tf.text=new
p.save(sys.argv[2])
print('ok')
