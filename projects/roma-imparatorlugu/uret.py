import argparse, subprocess, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

PARTS = [
("Roma'nın kuruluşu", "Roma'nın hikâyesi Tiber Nehri kıyısındaki yerleşimlerle başlar. Efsaneye göre Romulus ve Remus adlı ikizler bir dişi kurt tarafından büyütülür. Romulus'un şehri kurduğu anlatılır. Bu öykü Roma kimliğinin simgesidir; arkeoloji ise bölgede çok daha eski yerleşimler bulunduğunu gösterir."),
("Krallık dönemi", "Geleneksel kronoloji Roma'nın kuruluşunu MÖ 753 yılına tarihler. İlk yüzyıllarda şehir Latin ve Sabin topluluklarının etkisiyle büyüdü. Krallar döneminde surlar, tapınaklar ve kamusal alanlar gelişti."),
("Cumhuriyet", "MÖ 509'da krallığın sona erdiği ve Cumhuriyet döneminin başladığı kabul edilir. Yönetim senato, halk meclisleri ve seçilmiş magistralar arasında paylaşıldı. Patriciler ile plebler arasında uzun mücadeleler yaşandı."),
("Akdeniz'e açılış", "Kartaca ile yapılan Pön Savaşları Roma'yı Akdeniz'in en güçlü devletlerinden biri hâline getirdi. Fetihler zenginlik getirdi; fakat köle emeği, toprak eşitsizliği ve siyasi gerilimler de büyüdü."),
("Caesar ve iç savaş", "Cumhuriyetin son döneminde generallerin kişisel orduları ve siyasi rekabet sistemi sarstı. Julius Caesar'ın yükselişi iç savaşları hızlandırdı. Caesar MÖ 44'te öldürüldü; fakat eski düzen geri gelmedi."),
("Augustus", "Octavianus rakiplerini yenerek Augustus unvanını aldı ve Roma'nın ilk imparatoru oldu. Cumhuriyet kurumlarının görünüşü korunsa da gerçek güç imparatorun elinde toplandı. Görece istikrar dönemi Pax Romana olarak anıldı."),
("Saray ve gündelik hayat", "Roma kentinde forumlar, hamamlar, tiyatrolar ve amfitiyatrolar toplumsal yaşamın merkezindeydi. Saray ihtişamı ve siyaseti bir araya getiriyordu. Ancak toplumda büyük sınıfsal farklar vardı."),
("Kriz ve dönüşüm", "Üçüncü yüzyılda taht mücadeleleri, ekonomik sorunlar ve sınır baskıları imparatorluğu sarstı. Diocletianus yönetimi yeniden düzenledi. Konstantin döneminde Konstantinopolis yeni bir siyasi merkez olarak yükseldi."),
("Doğu ve Batı", "İmparatorluğun doğu ve batı bölgeleri farklı siyasi kaderler izledi. Batı'da merkezî otorite zayıfladı. 476 yılında son Batı Roma imparatorunun tahttan indirilmesi, geleneksel olarak Batı Roma'nın sonu kabul edilir."),
("Roma'nın mirası", "Doğu Roma, yani Bizans İmparatorluğu, Konstantinopolis'te yüzyıllarca yaşamaya devam etti. Roma'nın hukuk, mühendislik, şehircilik ve yönetim mirası sonraki çağları derinden etkiledi.")
]

def run(args):
    subprocess.run(args, check=True)

def stamp(seconds):
    ms = int(seconds * 1000)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, milli = divmod(rem, 1000)
    return f"{h:02}:{m:02}:{s:02},{milli:03}"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quality", choices=["480p", "720p"], default="720p")
    quality = parser.parse_args().quality
    blender = shutil.which("blender")
    if not blender:
        raise SystemExit("Blender bulunamadı")
    temp = OUT / "work"
    temp.mkdir(exist_ok=True)
    audio_files = []
    for i, (title, paragraph) in enumerate(PARTS, 1):
        mp3 = temp / f"voice-{i:02}.mp3"
        run(["edge-tts", "--voice", "tr-TR-AhmetNeural", "--text", paragraph, "--write-media", str(mp3)])
        audio_files.append(mp3)
    concat = temp / "audio.txt"
    concat.write_text("".join("file '" + p.as_posix() + "'\\n" for p in audio_files), encoding="utf-8")
    voice = temp / "voice.mp3"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(voice)])
    subtitles = []
    cursor = 0.0
    for i, (title, paragraph) in enumerate(PARTS, 1):
        duration = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(audio_files[i-1])
        ], text=True).strip())
        subtitles.append(f"{i}\\n{stamp(cursor)} --> {stamp(cursor + duration)}\\n{paragraph}\\n")
        cursor += duration
    srt = OUT / "roma-imparatorlugu.srt"
    srt.write_text("\\n".join(subtitles), encoding="utf-8")
    scene_script = ROOT / "projects/roma-imparatorlugu/blender_sahneleri.py"
    run([blender, "-b", "--python", str(scene_script), "--", quality])
    visual = ROOT / "visual.mp4"
    if not visual.exists():
        raise SystemExit("3D sahne videosu üretilemedi")
    final = OUT / "roma-imparatorlugu.mp4"
    subtitle_filter = "subtitles=" + str(srt) + ":force_style='FontName=DejaVu Sans,FontSize=18,Outline=2,Shadow=1,Alignment=2,MarginV=28'"
    run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(visual), "-i", str(voice),
         "-vf", subtitle_filter, "-map", "0:v:0", "-map", "1:a:0", "-shortest",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", str(final)])
    print("VIDEO_READY=" + str(final))

if __name__ == "__main__":
    main()
