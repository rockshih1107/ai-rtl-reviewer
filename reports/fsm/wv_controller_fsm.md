# FSM Analysis

File: `rtl/wv_controller.v`

## Detected States

- IDLE
- WRITE
- WAIT_WRITE
- VERIFY
- WAIT_VERIFY
- PULSE_RENEW
- DONE

## Detected Transitions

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

## Graph Outputs

- DOT: `reports/fsm/wv_controller.dot`
- PNG: `reports/fsm/wv_controller.png`
