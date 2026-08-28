---
description: 자연어 진행 라우터 — 세션 상태를 읽어 다음 단계 커맨드를 안내·실행 (트리거: "다음", "계속", "승인", "진행해")
allowed-tools: Bash(*), Read(*)
---

# /thesis:next — 다음 단계로 진행

사용자가 "다음", "계속", "승인", "좋아", "진행해" 등으로 진행 의사를 표현하면 이 커맨드가 실행됩니다.

## 실행 절차

1. 상태 라우터 실행:

   ```bash
   python .claude/skills/thesis-orchestrator/scripts/next_step_resolver.py
   ```

2. 출력 JSON의 `next_command`와 `description`을 사용자에게 한 줄로 안내합니다:

   ```
   ▶ 다음 단계: {description}
   ```

3. 곧바로 `next_command`에 해당하는 커맨드의 절차를 이어서 실행합니다 (사용자에게 커맨드를 다시 입력하라고 요구하지 않습니다).

4. `next_command`가 `/thesis:quick-start`이면 새 연구 시작 안내로 전환합니다.

## 규약

- 승인 성격의 발화("승인", "좋아", "OK")가 검토 체크포인트(HITL)에서 나오면 해당 검토 커맨드의 승인 경로로 처리합니다.
- "수정해줘 …" 형태의 발화는 이 커맨드가 아니라 현재 체크포인트 커맨드에 수정 피드백으로 전달합니다.
- 단계 완료를 보고할 때는 항상 마지막 줄에 다음 문구를 포함합니다:
  `다음으로 가려면 '다음'이라고 말하세요.`

$ARGUMENTS
