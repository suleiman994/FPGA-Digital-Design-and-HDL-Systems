module traffic_light_fsm(
    input  wire clk,
    input  wire rst,
    output reg  red,
    output reg  yellow,
    output reg  green
);
localparam RED = 2'd0;
localparam GREEN = 2'd1;
localparam YELLOW = 2'd2;

reg [1:0] state;
reg [3:0] timer;

always @(posedge clk) begin
    if (rst) begin
        state <= RED;
        timer <= 0;
    end else begin
        case (state)
            RED: begin
                if (timer == 4) begin
                    state <= GREEN;
                    timer <= 0;
                end else timer <= timer + 1'b1;
            end
            GREEN: begin
                if (timer == 6) begin
                    state <= YELLOW;
                    timer <= 0;
                end else timer <= timer + 1'b1;
            end
            default: begin
                if (timer == 1) begin
                    state <= RED;
                    timer <= 0;
                end else timer <= timer + 1'b1;
            end
        endcase
    end
end

always @(*) begin
    red = 1'b0;
    yellow = 1'b0;
    green = 1'b0;
    case (state)
        RED: red = 1'b1;
        GREEN: green = 1'b1;
        YELLOW: yellow = 1'b1;
        default: red = 1'b1;
    endcase
end
endmodule
