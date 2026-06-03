// ============================================================
// EMA MULTI-SENSOR OUTLIER DETECTION ENGINE
// Cora Z7 / PYNQ-Z2 — Pre-filter for tactile MLP inference
//
// Inputs : 4-channel sensor readings (16-bit each)
// Outputs: anomaly flag per channel (1 = outlier)
//
// EMA update (alpha = 1/16):
//   mean_new = mean + (x - mean) >> 4
//   var_new  = var  + (diff^2 - var) >> 4
//
// Anomaly: diff^2 > 4 * var  (|diff| > 2-sigma)
//
// Resource usage (Cora Z7, 125 MHz):
//   LUT: 2.88%   DSP: 6.06%   Power: 0.124W
//
// Part of: Tactile Sensor Perception Pipeline
// NIT Jalandhar, 2025-2026
// ============================================================

`timescale 1ns/1ps

module ema_outlier_4ch
(
    input  wire        clk,
    input  wire        rst_n,
    input  wire        sample_valid,        // 1-clock pulse: new data ready
    input  wire [15:0] ch_in [0:3],         // 4 sensor channels
    output reg  [3:0]  anomaly_out,         // bit per channel
    output reg         any_anomaly          // OR of all channels
);

localparam EMA_SHIFT = 4;   // alpha = 1/16

reg signed [17:0] ema_mean [0:3];
reg        [31:0] ema_var  [0:3];

genvar gi;
generate
for (gi = 0; gi < 4; gi = gi + 1) begin : CH

    wire signed [17:0] diff18;
    assign diff18 = $signed({2'b00, ch_in[gi]}) - ema_mean[gi];

    // Cap magnitude at 15 bits before squaring (prevents 32-bit overflow)
    wire signed [17:0] diff18_abs;
    assign diff18_abs = diff18[17] ? -diff18 : diff18;

    wire [14:0] diff_mag;
    assign diff_mag = (diff18_abs > 18'sd32767) ? 15'd32767 : diff18_abs[14:0];

    wire [29:0] diff_sq;
    assign diff_sq = diff_mag * diff_mag;

    wire [31:0] var4;
    assign var4 = (ema_var[gi] > 32'h3FFF_FFFF) ? 32'hFFFF_FFFF
                                                 : (ema_var[gi] << 2);

    wire anom_wire = sample_valid && ({2'b00, diff_sq} > var4);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            ema_mean[gi]    <= 18'sd0;
            ema_var[gi]     <= 32'd0;
            anomaly_out[gi] <= 1'b0;
        end else if (sample_valid) begin
            ema_mean[gi] <= ema_mean[gi]
                          + (($signed({2'b00, ch_in[gi]}) - ema_mean[gi]) >>> EMA_SHIFT);
            ema_var[gi]  <= ema_var[gi]
                          + (({2'b00, diff_sq} - ema_var[gi]) >>> EMA_SHIFT);
            anomaly_out[gi] <= anom_wire;
        end
    end
end
endgenerate

always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        any_anomaly <= 1'b0;
    else if (sample_valid)
        any_anomaly <= anomaly_out[0] | anomaly_out[1] |
                       anomaly_out[2] | anomaly_out[3];
end

endmodule
