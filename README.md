<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img alt="Humanoid software, tested on real hardware. Automation undergrad working on Unitree G1 arm–hand control, real-time voice interaction and ROS navigation. Open to humanoid / embodied-AI internships." src="assets/header-light.svg">
</picture>

<p align="center">
  <a href="#01--g1-grasps-and-lifts-a-bottle">G1 grasping</a> ·
  <a href="#02--g1-answers-spoken-questions-and-you-can-interrupt">G1 voice</a> ·
  <a href="#03--ros-1-patrol-car-from-clue-to-finish">ROS navigation</a> ·
  <a href="#try-it-without-a-robot">Try it offline</a> ·
  <a href="https://github.com/yjr-robotics/robotics-engineering-portfolio">Portfolio</a> ·
  <a href="#中文速览">中文</a>
</p>

I'm an automation undergraduate. I write the software between a plan and a moving robot: joint-level arm and hand control on a **Unitree G1**, a real-time audio pipeline that lets it answer spoken questions over its own fan noise, and the mission logic of a ROS patrol car. Everything below ran on real hardware, and each project says what was verified and what wasn't.

## 01 · G1 grasps and lifts a bottle

**On the robot:** a person sets the bottle where a vision hint says; the G1's left arm then follows a fixed trajectory, the Revo2 dexterous hand closes around the bottle, and the arm lifts it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/grasp-dark.svg">
  <img alt="Grasp control flow: pose check, arm_sdk weight 0 to 1, fold, raise, reach, thumb ready with feedback, grasp, lift, retract and weight 1 to 0. Any exception opens the hand, folds back, retracts outward, returns home and releases control. YOLOv8 + RGB-D only gives a placement hint and is not in the control loop." src="assets/grasp-light.svg">
</picture>

**What I built** · Python, `unitree_sdk2py` (DDS), Revo2 SDK over Modbus

- **Arm and hand on one timeline.** The grasp is split into phases. Within a phase the left arm's five commanded joints (shoulder, elbow, wrist roll) interpolate toward their targets at 50 Hz; the hand changes pose only at phase boundaries, so finger and arm motion never overlap. The thumb's pre-grasp position is checked against finger feedback before the grasp.
- **No jump when control changes hands.** Taking over ramps the `arm_sdk` weight 0 → 1 over 1 s while holding the measured pose; giving control back ramps it 1 → 0 the same way.
- **Exits are designed, not improvised.** Before moving, the controller compares the arm with a known safe pose: it eases back over 6 s if needed and refuses to start if any joint is more than 2.4 rad away. Any exception mid-motion opens the hand, folds and retracts the arm outward away from the bottle, returns home, then releases control.
- **Vision as a hint, not a loop.** YOLOv8 detection with an RGB-D camera tells the operator where to place the bottle.

**Scope:** fixed-trajectory grasp with human placement; there is no per-placement grasp success rate yet. Static depth readings were checked separately: 8 placements × 20 valid readings, per-placement spread 2–19 mm.

→ [Full write-up (in Chinese)](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/manipulation.md)

## 02 · G1 answers spoken questions, and you can interrupt

**On the robot:** you ask the G1 a question out loud; it looks the answer up in a local knowledge base and speaks it. Tell it to stop mid-answer and it stops and keeps listening. Ask something ambiguous and it asks you to be more specific.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/voice-dark.svg">
  <img alt="Voice pipeline: 16 kHz microphone, 90 Hz high-pass, streaming STFT 512/256, Wiener gain with a noise spectrum that updates slowly during speech, VAD gate with 300 ms pre-roll, streaming ASR. Final transcripts go through a queue to a worker thread for local retrieval: confident matches are spoken, ambiguous ones get a follow-up question, weak ones stay silent. Saying stop during playback stops it." src="assets/voice-light.svg">
</picture>

**What I built** · Python, NumPy, streaming ASR / TTS, G1 `AudioClient`

- **A streaming Wiener denoiser for the robot's own fan noise.** 512-point STFT with a 256-sample hop on 16 kHz audio. The noise spectrum starts from a prior recorded on the robot plus a 2 s calibration, and its update slows from α = 0.94 to 0.998 whenever VAD hears speech, so the voice is not absorbed into the noise estimate.
- **Audio never waits for an answer.** Streaming recognition pushes final transcripts into a queue; retrieval and speech playback run in a background worker thread, so the audio loop and the ASR connection never block.
- **Conversation rules.** Weak matches stay silent, ambiguous ones get a follow-up question, and during playback only a narrow "stop" channel stays open, so the robot's own voice cannot start a new question.

**Measured on the G1's onboard computer:** P95 compute 6.1 ms per 20 ms frame (real-time factor 0.30). On a 10 s noise-only replay the output level drops from −44.2 to −57.3 dBFS. These are latency and noise-floor numbers; speech-quality and word-error-rate tests are still to do.

→ [Full write-up (in Chinese)](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/voice.md)

## 03 · ROS 1 patrol car, from clue to finish

**On the real car:** after a spoken start cue, the car reads visual clues, visits task points in the order the clues imply, announces each one on arrival and drives to the finish. In one full re-run it identified all 4 clues correctly. Team result at the China Robot and Artificial Intelligence Competition (CRAIC): 2nd Prize in both the provincial round and the national final.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/nav-dark.svg">
  <img alt="Mission state machine: start cue, go to clue, recognize (on failure shift pose and re-shoot), order tasks from clues, navigate with move_base and TEB, check arrival by position and yaw, announce, next task or finish. A velocity guard between the planner and the base uses LiDAR and the footprint to scale down only the velocity component toward a nearby obstacle, and stops translation when time to collision is too short." src="assets/nav-light.svg">
</picture>

**What I built** · ROS 1 Melodic, Python, `move_base`, TEB

- **Mission state machine** that orders tasks from the recognized clues, re-shoots from a shifted pose when recognition fails, and announces only after arrival is confirmed by position and heading.
- **Velocity guard node** between `move_base`/TEB and the base. From LiDAR points and the car's footprint it computes each obstacle's clearance, closing speed and time to collision. Near an obstacle it scales down only the velocity component heading into it, so the car can keep moving along a wall; when clearance or time to collision gets too small, it stops translation.

→ [Full write-up (in Chinese)](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/navigation.md)

## Try it without a robot

Two small programs from my [portfolio](https://github.com/yjr-robotics/robotics-engineering-portfolio) run offline on synthetic data, using only the Python standard library:

```bash
git clone https://github.com/yjr-robotics/robotics-engineering-portfolio.git
cd robotics-engineering-portfolio
python3 examples/depth_summary.py   # depth mean, spread and offset per bottle placement
python3 examples/event_check.py     # flags the first out-of-order event in a Q&A or navigation run
```

<details>
<summary>Sample output of <code>depth_summary.py</code></summary>

```text
pose,count,mean_mm,range_mm,delta_from_reference_mm
reference,3,500.00,4.00,+0.00
farther,3,515.00,4.00,+15.00
nearer,3,493.00,4.00,-7.00
```

</details>

## Toolbox

| Area | What I used | Where |
| --- | --- | --- |
| Robot control | Python · `unitree_sdk2py` (DDS `LowCmd` / `LowState`) · Revo2 SDK (Modbus over serial) | G1 arm and hand |
| Audio & speech | NumPy (STFT, Wiener filter, VAD) · streaming ASR / TTS · G1 `AudioClient` | G1 voice Q&A |
| Perception | YOLOv8 · OpenCV · RGB-D camera | Bottle detection, depth statistics |
| Navigation | ROS 1 Melodic · `move_base` · TEB · LiDAR | Patrol car |
| Engineering | Linux · SSH · Git · `unittest` | On and off the robot |

## How I work with real robots

- **Empty-handed, small and slow first.** A new motion runs without load, at small amplitude and low speed, before the full sequence.
- **Every exit is part of the design.** Hand-over, abort and release get the same care as the main motion.
- **Claims match the evidence.** Each project separates what ran on hardware from what was measured on its own, and names what has not been tested yet.

**Looking for:** R&D internships in humanoid manipulation, embodied AI or robot software, on teams that put code on real robots.

## 中文速览

自动化专业本科生，正在寻找人形机器人、具身智能方向的研发实习。

- **宇树 G1 抓瓶与抬臂**：用 Python 开发左臂与 Revo2 灵巧手的协同控制，按动作阶段同步关节轨迹和手指开合，设计了控制权平滑切换和中断回撤；YOLOv8 与 RGB-D 给出摆位提示。由人调整水瓶位置后，真机沿固定轨迹抓瓶、抬起。
- **G1 实时语音问答**：流式 Wiener 滤波处理持续风噪，有人声时放缓噪声谱更新；用消息队列分开处理流式识别与后台问答，接入本地检索和播报。真机支持口述提问、打断回答和歧义追问。
- **ROS 1 自主巡航**：巡航状态机按视觉线索调整任务顺序，识别失败时换位补拍，到点后播报；在 move_base 与 TEB 的速度输出端加入按碰撞时间限速的节点。一次实车复测正确识别全部 4 处线索，团队获中国机器人及人工智能大赛省赛、国赛二等奖。

各项目的中文说明见[作品集](https://github.com/yjr-robotics/robotics-engineering-portfolio)。

<sub>Diagrams are generated by <a href="tools/make_assets.py"><code>tools/make_assets.py</code></a>. The header plots the commanded joint targets of my grasp controller, not logged data.</sub>
