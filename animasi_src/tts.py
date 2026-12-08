import json, torch, soundfile as sf, sys
from transformers import VitsModel, AutoTokenizer
m = VitsModel.from_pretrained("facebook/mms-tts-zlm"); t = AutoTokenizer.from_pretrained("facebook/mms-tts-zlm")
m.speaking_rate = float(sys.argv[1]) if len(sys.argv)>1 else 1.0
m.noise_scale = 0.6
out={}
for k,txt in json.load(open("lines.json")):
    torch.manual_seed(7)
    with torch.no_grad(): w = m(**t(txt, return_tensors="pt")).waveform[0].numpy()
    sf.write(f"vo_{k}.wav", w, 16000); out[k]=len(w)/16000
print(json.dumps(out), sum(out.values()))
