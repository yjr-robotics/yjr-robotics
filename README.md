<p>
<picture>
  <source media="(max-width: 560px) and (prefers-color-scheme: dark)" srcset="assets/compact-dark.svg">
  <source media="(max-width: 560px)" srcset="assets/compact-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img src="assets/header-light.svg" alt="Humanoid software, tested on real hardware. The traces show planned G1 left-arm targets.">
</picture>
</p>

自动化本科生 · **人形机器人与具身智能研发实习**

**[实拍](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/media/g1-transfer.mp4)** · [臂手代码](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/examples/arm_hand.md) · [语音](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/voice.md) · [巡航](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/navigation.md) · [作品集](https://github.com/yjr-robotics/robotics-engineering-portfolio)

## G1 · 抓起水瓶，移到箱口松手

人工按视觉提示摆瓶，左臂沿固定轨迹抓取。

<p align="center">
  <a href="https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/media/g1-transfer.mp4"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/held.jpg">
    <img src="assets/g1-lift.webp" width="480" alt="同一次真机实拍的第 16–24 秒，灵巧手合拢，左臂将瓶底抬离桌面。">
  </picture></a>
</p>

[48 秒实拍](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/media/g1-transfer.mp4) · [控制与摆位](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/manipulation.md) · [完整时序](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/examples/arm_hand.md) · [源码](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/examples/arm_hand.py)

**先合指，再抬臂。** 我用 Python 协调左臂五个关节和 Revo2 灵巧手。下图用合成指令半速回放。手型切换时，五轴保持预抓目标。

<p align="center">
<a href="https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/examples/arm_hand.md"><picture>
  <source media="(max-width: 665px) and (prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/replay/pick-dark-small.png">
  <source media="(max-width: 665px) and (prefers-reduced-motion: reduce)" srcset="assets/replay/pick-light-small.png">
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/replay/pick-dark-wide.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/replay/pick-light-wide.png">
  <source media="(max-width: 665px) and (prefers-color-scheme: dark)" srcset="assets/replay/pick-dark-small.gif">
  <source media="(max-width: 665px)" srcset="assets/replay/pick-light-small.gif">
  <source media="(prefers-color-scheme: dark)" srcset="assets/replay/pick-dark-wide.gif">
  <img width="760" src="assets/replay/pick-light-wide.gif" alt="合成指令。预抓到抬臂的半速回放。五轴目标从 4.50 秒保持到 6.00 秒，拇指预备后发出握瓶指令，6.02 秒开始抬臂。">
</picture></a>
</p>

<details>
<summary>看 Python 阶段表和五轴保持的实现</summary>

```python
PICK = (
    Phase("reach", 75, arm=REACH),
    Phase("thumb", 35, hand="ready"),
    Phase("close", 40, hand="grip"),
    Phase("lift",  60, arm=LIFT),
)
```

`thumb` 和 `close` 只指定手型。每段开始时，`target_for()` 从上一段末尾继承未指定的目标。若一段同时指定手臂、手型和控制权重中的两项或更多，程序就拒绝这段指令。

```python
def target_for(start, phase):
    updates = {}
    for key in ("arm", "hand", "weight"):
        value = getattr(phase, key)
        if value is not None:
            updates[key] = value
    if len(updates) > 1:
        raise ValueError("mixed targets")
    return replace(start, **updates)
```

[查看分段插值和回放](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/examples/arm_hand.md) · [查看时序测试](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/tests/test_arm_hand.py)

</details>

## G1 · 在风扇噪声下回答问题

G1 能听取口述问题、检索本地知识库并播报答案，也能按口令停止播报。我开发了流式 Wiener 降噪前端，用消息队列把识别与问答分开。**10 秒纯风噪回放中，RMS 电平降低 13.13 dB。**

[降噪、检索与打断](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/voice.md)

## ROS 1 · 巡航与沿墙限速

我用状态机调度识别、导航和播报，在 `move_base` 的 TEB 局部规划器和底盘之间加入激光限速节点。单侧靠墙减速时，保留沿墙速度。一次备赛复测中，**4 处线索全部识别正确**。

中国机器人及人工智能大赛自主巡航赛项 · 团队获国赛、省赛二等奖

[巡航架构与实车复测](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/projects/navigation.md) · [速度分解示例](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/examples/wall_velocity.py)

---

[在电脑上运行三个示例](https://github.com/yjr-robotics/robotics-engineering-portfolio/blob/main/examples/README.md) · Python 标准库，使用合成输入。

<sub>头图绘制的是左臂计划关节目标。<a href="tools/make_assets.py">查看头图生成脚本</a></sub>
