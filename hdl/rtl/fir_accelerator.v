module fir_accelerator #(
    parameter DATA_WIDTH = 16,
    parameter COEFF_WIDTH = 16
)(
    input  wire                         clk,
    input  wire                         rst,
    input  wire signed [DATA_WIDTH-1:0] sample_in,
    input  wire                         valid_in,
    output reg  signed [31:0]           sample_out,
    output reg                          valid_out
);
localparam signed [COEFF_WIDTH-1:0] C0 = 16'sd1024;
localparam signed [COEFF_WIDTH-1:0] C1 = 16'sd2048;
localparam signed [COEFF_WIDTH-1:0] C2 = 16'sd1024;

reg signed [DATA_WIDTH-1:0] z1;
reg signed [DATA_WIDTH-1:0] z2;

always @(posedge clk) begin
    if (rst) begin
        z1 <= 0;
        z2 <= 0;
        sample_out <= 0;
        valid_out <= 1'b0;
    end else begin
        valid_out <= valid_in;
        if (valid_in) begin
            sample_out <= sample_in * C0 + z1 * C1 + z2 * C2;
            z2 <= z1;
            z1 <= sample_in;
        end
    end
end
endmodule
