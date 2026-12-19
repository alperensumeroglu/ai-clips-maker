# AI Clips Maker

A Python project exploring how to find excerpts in long recordings and frame them as short clips. The video-processing foundation is adapted from [ClipsAI](https://github.com/ClipsAI/clipsai). This repository preserves the upstream [MIT license and copyright notice](LICENSE-ClipsAI).

## Provenance and project work

- **Upstream foundation.** This project incorporates ClipsAI code for media handling, transcription, diarization, and speaker-aware reframing. The resizer originated in ClipsAI.
- **What this repository documents.** The project includes a renamed and adapted transcript-segmentation area. The accompanying [portfolio report](https://www.alperensumeroglu.com/projects/ai-clips-maker/) documents controlled tests for crop geometry and scene timing, including a crop that extended past the right edge of the source frame.
- **What changed here.** The crop calculation now uses the source frame dimensions to keep the result within all four boundaries. The regression check runs without downloading models.

## 📚 Contents  
- [📦 Features](#-features)  
- [Verification and runtime status](#verification-and-runtime-status)
- [🔍 How It Works](#-how-it-works)  
- [⚙️ Tech Stack](#-tech-stack)  
- [🎯 Use Cases](#-use-cases)  
- [🧪 Tests](#-tests)  
- [🗺 Roadmap](#-roadmap)  
- [🤝 Contribute](#-contribute)  
- [👤 Author](#-author)  
- [🎧 Weekly Rewind Podcast](#-weekly-rewind-podcast)  
- [📄 License](#-license)

---

## 📦 Features  
- 🎞️ Auto-segment videos based on speech & scene shifts  
- 🧠 Word-level transcription using WhisperX  
- 🗣️ Speaker diarization (who spoke when) via Pyannote  
- 🪄 Face/body-aware cropping focused on active speaker  
- 📐 Output formats: 9:16 (vertical), 1:1 (square), 16:9 (wide)  
- 🔌 Modular and easily extensible pipeline

---

## Verification and runtime status

Run the offline geometry regression check from the repository root with Python 3.10 or later.

```sh
python3 scripts/check_crop_bounds.py
```

This check loads only the crop helper and rectangle class. It does not run inference or render a video. The current source tree still has a package-directory mismatch and outdated imports in its public API. End-to-end installation and model execution have not been verified in this revision.

## 🎯 Optional: Pegasus Highlight Ranking (TwelveLabs)

`ClipFinder` proposes candidate clips from the **transcript** — it reasons over
text, not pixels. If you want to pick the clips most likely to go viral, you can
add an opt-in second pass that actually *watches* the video using
[TwelveLabs](https://twelvelabs.io) **Pegasus** video-understanding model and
ranks the candidates by viral potential.

This is fully optional and changes nothing about the default pipeline.

```bash
pip install ai-clips-maker[twelvelabs]
export TWELVELABS_API_KEY="your_key"   # free tier at https://twelvelabs.io
```

```python
from ai_clips_maker import ClipFinder, PegasusHighlightRanker

clips = ClipFinder().find_clips(transcription=transcription)

# Pegasus watches each candidate window and scores it 0–100.
ranker = PegasusHighlightRanker()  # reads TWELVELABS_API_KEY from the env
ranked = ranker.rank_clips(
    clips,
    video_url="https://your-host.com/video.mp4",  # publicly reachable URL
    top_k=5,
)

for clip, score in ranked:
    print(score, clip.begin_sec, clip.finish_sec)
```

> Get a free API key at [twelvelabs.io](https://twelvelabs.io) — there's a
> generous free tier.

---

## 🔍 How It Works  
1. 🎧 Extracts audio from video  
2. ✍️ Transcribes speech using WhisperX  
3. 🧍 Identifies speakers with Pyannote  
4. 🎬 Detects scene changes & speaker shifts  
5. 🎯 Crops video around active speaker’s position  
6. 📤 Exports clips in desired format  

---

## ⚙️ Tech Stack  

| 🔧 Module         | 🧠 Technology                                     | 💡 Purpose                                              |
|------------------|---------------------------------------------------|----------------------------------------------------------|
| Transcription     | [WhisperX](https://github.com/m-bain/whisperx)   | Word-level speech-to-text with timestamps               |
| Diarization       | [Pyannote.audio](https://github.com/pyannote/pyannote-audio) | Speaker segmentation (who spoke when)              |
| Video Processing  | [OpenCV](https://opencv.org/), [PyAV](https://github.com/PyAV-Org/PyAV) | Frame-by-frame video control        |
| Scene Detection   | [Scenedetect](https://github.com/Breakthrough/PySceneDetect) | Detects shot boundaries                                 |
| ML Inference      | [PyTorch](https://pytorch.org/)                  | Powering WhisperX & Pyannote models                     |
| Data Handling     | [NumPy](https://numpy.org/), [Pandas](https://pandas.pydata.org/) | Transcription & clip structuring              |
| Media Utilities   | [ffmpeg](https://ffmpeg.org/), [libmagic](https://linux.die.net/man/3/libmagic) | Media decoding + type detection      |
| Testing Framework | [pytest](https://docs.pytest.org/)              | End-to-end and unit testing support                     |
| Highlight Ranking *(optional)* | [TwelveLabs Pegasus](https://twelvelabs.io) | Video-aware viral scoring of candidate clips            |

> All tools were selected for speed, flexibility, and production-grade stability.

---

## 🎯 Use Cases  
- 🎙 **Podcasters** clipping episodes into shareable highlights  
- 📚 **Teachers** summarizing lecture content  
- 📱 **Social media teams** repurposing YouTube for Reels  
- 🧠 **Developers** automating video workflows  
- 🚀 **Startups** building AI-based content tools

---

## 🧪 Tests  

```bash
# Run test suite
pytest tests/
```

> Covers all components: transcriber, diarizer, clip detector, resizer.

---

## 🗺 Roadmap  

| Status | Feature                                            | Note                         |
|--------|----------------------------------------------------|------------------------------|
| ✅     | Core pipeline: Transcribe → Diarize → Detect       | Implemented in v1.0          |
| ✅     | Speaker-aware video cropping                       | Production ready             |
| 🚧     | Multi-language subtitle generation                 | Planned for Q2 2025          |
| 📌     | Auto-caption overlay                               | In design phase              |
| 🧪     | Web UI (upload + preview clips)                    | Prototype in progress        |
| 🧠     | HuggingFace or Streamlit live demo                 | On backlog                   |

---

## 🤝 Contribute  

We welcome pull requests, ideas, and feedback.

```bash
# Fork the repo
git clone https://github.com/alperensumeroglu/ai-clips-maker.git
cd ai-clips-maker

# Create feature branch
git checkout -b feat/your-feature

# Make changes, commit, and push
git commit -am "Add feature"
git push origin feat/your-feature
```

Before contributing, please review open issues and coding style guide.

---

## 👤 Author  

**Alperen Sümeroğlu**  
Computer Engineer • Entrepreneur • World Explorer 🌍  
15+ European countries explored ✈️

- 🔗 [LinkedIn](https://www.linkedin.com/in/alperensumeroglu/)  
- 🧠 [LeetCode](https://leetcode.com/u/alperensumeroglu/)  
- 🚀 [Daily.dev](https://app.daily.dev/alperensumeroglu)  

> *“Let your code tell your story — clean, powerful, and useful.”*

---

## 🎧 Weekly Rewind Podcast  

🎤 Weekly insights on AI, tech, and building globally — by Alperen Sümeroğlu.

> 🚀 What does it take to grow as a Computer Engineering student, build projects, and explore global innovation?

This API is part of a bigger journey I share in **Weekly Rewind** — my real-time documentary **podcast series**, where I reflect weekly on coding breakthroughs, innovation insights, startup stories, and lessons from around the world.

### 💡 What is Weekly Rewind?
A behind-the-scenes look at real-world experiences, global insights, and hands-on learning. Each episode includes:

- 🔹 Inside My Coding & Engineering Projects  
- 🔹 Startup Ideas & Entrepreneurial Lessons  
- 🔹 Trends in Tech & AI  
- 🔹 Innovation from 15+ Countries  
- 🔹 Guest Conversations with Builders & Engineers  
- 🔹 Productivity, Learning & Growth Strategies  

**🎧 Listen now:**  
- [Spotify](https://open.spotify.com/show/3Lc5ofiXh93wYI8Sx7MFCK)  
- [YouTube](https://www.youtube.com/playlist?list=PLSN_hxkfsxbbd_qD87kn1SVvnR41IbuGc)  
- [Medium](https://medium.com/@alperensumeroglu)  
- [LinkedIn](https://www.linkedin.com/company/weekly-rewind-tech-ai-entrepreneurship-podcast/)  

> *“True learning isn’t in tutorials — it’s in building, exploring, and reflecting.”*

---

## 📄 License  

See [LICENSE](LICENSE) for the project license and [LICENSE-ClipsAI](LICENSE-ClipsAI) for the original upstream MIT notice.
