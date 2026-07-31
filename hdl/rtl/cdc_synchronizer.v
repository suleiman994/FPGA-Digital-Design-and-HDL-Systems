module cdc_synchronizer(
    input  wire clk_dst,
    input  wire rst_dst,
    input  wire async_in,
    output reg  sync_out
);
(* ASYNC_REG = "TRUE" *) reg sync_ff1;

always @(posedge clk_dst) begin
    if (rst_dst) begin
        sync_ff1 <= 1'b0;
        sync_out <= 1'b0;
    end else begin
        sync_ff1 <= async_in;
        sync_out <= sync_ff1;
    end
end
endmodule
