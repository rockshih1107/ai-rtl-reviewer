`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 2026/04/16 09:12:58
// Design Name: 
// Module Name: wv_controller
// Project Name: 
// Target Devices: 
// Tool Versions: 
// Description: 
// 
// Dependencies: 
// 
// Revision:
// Revision 0.01 - File Created
// Additional Comments:
// 
//////////////////////////////////////////////////////////////////////////////////


module wv_controller (
    input wire clk,
    input wire match,
    input wire rst,
    input wire pulse_done,
    input wire start,
    input wire wv_rst,
    input wire pulse_updated,

    output reg write_en,
    output reg verify_en,
    output reg wv_busy,
    output reg done
);

  parameter IDLE= 3'd0,
              WRITE =3'd1, 
              WAIT_WRITE  = 3'd2,
              VERIFY      = 3'd3,
              WAIT_VERIFY = 3'd4,
              PULSE_RENEW = 3'd5,
              DONE        = 3'd6;


  reg [2:0] state, next_state;




  always @(posedge clk or posedge rst or posedge wv_rst) begin
    if (rst || wv_rst) begin
      state <= IDLE;
    end else begin
      state <= next_state;
    end

  end


  always @(*) begin
    next_state = state;
    case (state)
      IDLE: begin
        if (start && !match) next_state = WRITE;
        else if (start && match) next_state = DONE;
        else next_state = IDLE;
      end

      WRITE: begin
        next_state = WAIT_WRITE;
      end

      WAIT_WRITE: begin
        if (pulse_done) next_state = VERIFY;
      end

      VERIFY: begin
        next_state = WAIT_VERIFY;
      end

      WAIT_VERIFY: begin
        if (match) next_state = DONE;
        else next_state = PULSE_RENEW;
      end

      PULSE_RENEW: begin
        if (match) next_state = DONE;
        else if (pulse_updated) next_state = WRITE;
        else next_state = PULSE_RENEW;
      end

      DONE: begin
        next_state = DONE;
      end
      
      default: begin

    next_state = IDLE;

end
    endcase
  end


  always @(*) begin
    write_en  = 0;
    verify_en = 0;
    done      = 0;
    wv_busy   = 0;

    case (state)
      WRITE: begin
        write_en = 1;
        wv_busy  = 1;
      end
      WAIT_WRITE:  wv_busy = 1;
      VERIFY: begin
        verify_en = 1;
        wv_busy   = 1;
      end
      WAIT_VERIFY: wv_busy = 1;
      PULSE_RENEW: wv_busy = 1;

      DONE: done = 1;
      default: begin
    write_en = 0;
    verify_en = 0;
    wv_busy = 0;
    done = 0;
end
    endcase
  end


endmodule



