`timescale 1ns/1ps
module tb_counter;
reg clk = 0;
reg rst = 1;
reg enable = 0;
wire [7:0] count;

counter dut(
    .clk(clk),
    .rst(rst),
    .enable(enable),
    .count(count)
);

always #5 clk = ~clk;

initial begin
    #20 rst = 0;
    enable = 1;
    #100;
    enable = 0;
    #20;
    $finish;
end
endmodule
