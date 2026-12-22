# PedalMeet plugin for Claude

**This plugin works only with the PedalMeet app.** Get the app: [PedalMeet on TestFlight (iPhone)](https://testflight.apple.com/join/aHEJF7bu)

PedalMeet is an app for riding indoor trainers together over a video call. This plugin adds one skill, `pedalmeet-workout-photo`. Send Claude a photo of the workout table from an indoor cycling class. Claude writes the table out as text and asks you to check it. Once you confirm, Claude makes a `.pedalmeet` file that you open and save in the PedalMeet app. Other apps can't read this file.

The iPhone app is in beta on TestFlight, and places are limited. The Android app is in a closed test. The skill talks to you in Korean.

## Install

**claude.ai**

1. Open [Plugins](https://claude.ai/customize/plugins) and select **Add > Add marketplace**.
2. Enter `jkkim5610/pedalmeet-claude-plugin`.
3. Select **PedalMeet**, then **Add**.

**Claude Code**

```bash
claude plugin marketplace add jkkim5610/pedalmeet-claude-plugin
claude plugin install pedalmeet@pedalmeet-plugins
```

## Example

Attach a photo of the workout table and write:

> 이 워크아웃 표를 페달미트 워크아웃으로 만들어 줘
> (Make this workout table into a PedalMeet workout)

Claude shows the intervals it read, with the time, target, cadence, and position of each one, and lists anything it had to guess. Reply with corrections, or say it's right. You then get a file such as `포지션_리듬_A.pedalmeet`. On your phone, share or open that file with PedalMeet and save it.

## What you need

- Claude's code execution feature, turned on in claude.ai. In Claude Code, you need Python 3.
- The PedalMeet app

## What the plugin does on your system

- It runs one Python script, `scripts/make_workout.py`, where Claude runs code: on your computer in Claude Code, or in Claude's code execution environment on claude.ai.
- The script reads the workout JSON that Claude wrote, checks it, and writes one `.pedalmeet` file. It uses only the Python standard library.
- The script doesn't use the network. The plugin has no hooks and no MCP servers.
- Claude reads the photo in your conversation. The skill tells Claude to leave the names, heart rates, and dates of class members in the photo out of the file. Check the workout name and interval names before you share a file.

## License

[MIT](LICENSE). The license covers this plugin, not the PedalMeet app.

---

# PedalMeet 플러그인 (한국어)

**이 플러그인은 PedalMeet(페달미트) 앱 전용입니다.** 앱 받기: [TestFlight의 PedalMeet (아이폰)](https://testflight.apple.com/join/aHEJF7bu)

PedalMeet은 화상통화를 하면서 평로라를 같이 타는 앱입니다. 이 플러그인에는 `pedalmeet-workout-photo` 스킬 하나가 들어 있습니다. 실내 자전거 수업의 워크아웃 표를 찍어 보내면 Claude가 표를 글로 옮겨 맞는지 물어봅니다. 맞다고 하면 PedalMeet 앱에서 열어 저장할 수 있는 `.pedalmeet` 파일을 만듭니다. 다른 앱에서는 이 파일을 열 수 없습니다.

아이폰 앱은 TestFlight 베타이고 자리가 한정돼 있습니다. 안드로이드 앱은 비공개 테스트 중입니다.

## 설치

**claude.ai**

1. [Plugins](https://claude.ai/customize/plugins)에서 **Add > Add marketplace**를 누릅니다.
2. `jkkim5610/pedalmeet-claude-plugin`을 넣습니다.
3. **PedalMeet**을 고르고 **Add**를 누릅니다.

**Claude Code**

```bash
claude plugin marketplace add jkkim5610/pedalmeet-claude-plugin
claude plugin install pedalmeet@pedalmeet-plugins
```

## 사용 예시

워크아웃 표 사진을 올리고 이렇게 씁니다.

> 이 워크아웃 표를 페달미트 워크아웃으로 만들어 줘

Claude가 읽은 구간의 시간, 목표, 케이던스, 자세를 표로 보여 주고, 추측한 곳이 있으면 따로 적습니다. 고칠 곳을 말하거나 맞다고 답하면 `포지션_리듬_A.pedalmeet` 같은 파일을 받습니다. 폰에서 그 파일을 PedalMeet으로 열거나 공유해서 저장합니다.

## 필요한 것

- claude.ai에서는 Claude의 코드 실행 기능을 켜야 합니다. Claude Code에서는 Python 3이 필요합니다.
- PedalMeet 앱

## 플러그인이 하는 일

- 파이썬 스크립트 `scripts/make_workout.py` 하나를 실행합니다. Claude Code에서는 내 컴퓨터에서, claude.ai에서는 Claude의 코드 실행 환경에서 돌아갑니다.
- 스크립트는 Claude가 쓴 워크아웃 JSON을 읽어 검사하고 `.pedalmeet` 파일 하나를 씁니다. 파이썬 표준 라이브러리만 씁니다.
- 스크립트는 네트워크를 쓰지 않습니다. 플러그인에는 훅과 MCP 서버가 없습니다.
- 사진은 대화 안에서 Claude가 읽습니다. 스킬은 사진 속 회원의 이름, 심박, 날짜를 파일에 넣지 말라고 Claude에게 지시합니다. 파일을 남에게 보내기 전에 워크아웃 이름과 구간 이름을 확인해 주세요.

## 라이선스

[MIT](LICENSE). 이 플러그인에만 적용되고 PedalMeet 앱에는 적용되지 않습니다.
