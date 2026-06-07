# RTL Review Report

File: `rtl/wv_controller.v`

## Tool Status

- Verible lint completed.

## HIGH

- None

## MEDIUM

- rtl/wv_controller.v:62:3-8: Use 'always_comb' instead of 'always @*'. [Style: combinational-logic] [always-comb]
- rtl/wv_controller.v:107:3-8: Use 'always_comb' instead of 'always @*'. [Style: combinational-logic] [always-comb]

## LOW

- rtl/wv_controller.v:3:12: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:4:13: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:5:3: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:7:16: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:9:17: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:10:19: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:11:18: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:12:16: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:13:3: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:14:17: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:15:3: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:19:3: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:38:13-16: Explicitly define a storage type for every parameter and localparam, (IDLE). [Style: constants] [explicit-parameter-storage-type]
- rtl/wv_controller.v:39:27: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]
- rtl/wv_controller.v:97:1-6: Remove trailing spaces. [Style: trailing-spaces] [no-trailing-spaces]

## INFO

- None

## FSM States

- IDLE
- WRITE
- WAIT_WRITE
- VERIFY
- WAIT_VERIFY
- PULSE_RENEW
- DONE

## FSM Transitions

- IDLE -> WRITE
- IDLE -> DONE
- IDLE -> IDLE
- WRITE -> WAIT_WRITE
- WAIT_WRITE -> VERIFY
- VERIFY -> WAIT_VERIFY
- WAIT_VERIFY -> DONE
- WAIT_VERIFY -> PULSE_RENEW
- PULSE_RENEW -> DONE
- PULSE_RENEW -> WRITE
- PULSE_RENEW -> PULSE_RENEW
- DONE -> DONE

## FSM Graph

- DOT: `reports/fsm/wv_controller.dot`
- PNG: `reports/fsm/wv_controller.png`
