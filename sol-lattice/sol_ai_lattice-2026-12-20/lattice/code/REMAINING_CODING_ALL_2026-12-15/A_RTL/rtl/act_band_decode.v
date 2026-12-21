`timescale 1ns/1ps

module act_band_decode (
    input  wire [8:0] act,
    output reg  [2:0] band,
    output wire       is_sol,
    output wire       is_loopback,
    output wire       is_valid,
    output wire       routable
);
    localparam [2:0] BAND_COMMAND      = 3'd0,
                     BAND_MONITORING   = 3'd1,
                     BAND_INTERVENTION = 3'd2,
                     BAND_RESTORATION  = 3'd3,
                     BAND_PROTECTION   = 3'd4,
                     BAND_SCIENCE      = 3'd5,
                     BAND_NONE         = 3'd7;

    assign is_sol      = (act == 9'd0);
    assign is_loopback = (act == 9'd256);
    assign is_valid    = (act <= 9'd256);
    assign routable    = (act >= 9'd1) && (act <= 9'd255);

    always @* begin
        if      (act >= 9'd1   && act <= 9'd15)  band = BAND_COMMAND;
        else if (act >= 9'd16  && act <= 9'd95)  band = BAND_MONITORING;
        else if (act >= 9'd96  && act <= 9'd165) band = BAND_INTERVENTION;
        else if (act >= 9'd166 && act <= 9'd215) band = BAND_RESTORATION;
        else if (act >= 9'd216 && act <= 9'd245) band = BAND_PROTECTION;
        else if (act >= 9'd246 && act <= 9'd255) band = BAND_SCIENCE;
        else                                     band = BAND_NONE;
    end
endmodule
