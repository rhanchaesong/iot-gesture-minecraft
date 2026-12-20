# 손 제스처 인식 기반 비접촉 스마트 환경 제어 디지털 트윈 시스템

한신대학교 2026-2학기 자율지능IoT시스템 기말고사 프로젝트 소스코드입니다.

## 파일 구성
- `gesture_recognition.py`: 라즈베리파이 5에서 USB 웹캠과 MediaPipe를 이용해 손 제스처(2초 이상 유지)를 인식하고 Mobius 서버로 전송하는 코드
- `minecraft_controller.py`: PC에서 Mobius MQTT 알림을 구독하여 Minecraft 디지털 트윈 월드 내 블록을 제어하는 코드

## 실행 순서
1. Mobius 서버 실행: `node mobius.js`
2. nCube:Thyme 실행: `node thyme.js`
3. Minecraft Spigot 서버 실행: `java -Xms1G -Xmx8G -jar spigot-26.3.jar`
4. PC 제어 스크립트 실행: `python minecraft_controller.py`
5. 라즈베리파이 인식 스크립트 실행: `python gesture_recognition.py`
