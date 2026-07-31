module uart_tx #(
    parameter CLKS_PER_BIT = 16
)(
    input  wire       clk,
    input  wire       rst,
    input  wire       start,
    input  wire [7:0] data,
    output reg        tx,
    output reg        busy
);
reg [3:0] bit_index;
reg [15:0] clock_count;
reg [9:0] frame;

always @(posedge clk) begin
    if (rst) begin
        tx <= 1'b1;
        busy <= 1'b0;
        bit_index <= 0;
        clock_count <= 0;
        frame <= 10'h3FF;
    end else if (start && !busy) begin
        frame <= {1'b1, data, 1'b0};
        busy <= 1'b1;
        bit_index <= 0;
        clock_count <= 0;
        tx <= 1'b0;
    end else if (busy) begin
        if (clock_count == CLKS_PER_BIT - 1) begin
            clock_count <= 0;
            if (bit_index == 9) begin
                busy <= 1'b0;
                tx <= 1'b1;
            end else begin
                bit_index <= bit_index + 1'b1;
                tx <= frame[bit_index + 1'b1];
            end
        end else begin
            clock_count <= clock_count + 1'b1;
        end
    end
end
endmodule
