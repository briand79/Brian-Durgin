`timescale 1ns/1ps

module eight_laws_gate (
    input  wire [8:0] act,
    input  wire [8:0] law_viol,
    input  wire [3:0] action_law,
    input  wire       sig_ok,
    input  wire       congress_auth,
    input  wire       critical,
    input  wire       quorum_ok,
    input  wire       read_only,
    input  wire       loopback_req,
    input  wire       all_stop,
    output wire       allow,
    output wire       loopback_allow,
    output reg  [3:0] deny_reason,
    output reg  [3:0] top_viol_law,
    output wire [2:0] band,
    output wire       is_sol,
    output wire       is_loopback
);
    localparam [3:0] DENY_NONE     = 4'd0,
                     DENY_ALL_STOP = 4'd1,
                     DENY_SOL      = 4'd2,
                     DENY_INVALID  = 4'd3,
                     DENY_LOOPBACK = 4'd4,
                     DENY_LAW      = 4'd5,
                     DENY_SIG      = 4'd6,
                     DENY_LAW7     = 4'd7,
                     DENY_LAW8     = 4'd8,
                     DENY_QUORUM   = 4'd9,
                     DENY_BAD_LAW  = 4'd10;

    wire routable;
    wire is_valid;
    act_band_decode decode (
        .act(act), .band(band), .is_sol(is_sol),
        .is_loopback(is_loopback), .is_valid(is_valid), .routable(routable)
    );

    integer i;
    always @* begin
        top_viol_law = 4'hF;
        for (i = 8; i >= 0; i = i - 1)
            if (law_viol[i])
                top_viol_law = i[3:0];
    end

    wire read_exempt = read_only && (band == 3'd1 || band == 3'd5);

    always @* begin
        if (all_stop)                                    deny_reason = DENY_ALL_STOP;
        else if (is_sol)                                 deny_reason = DENY_SOL;
        else if (!is_valid)                              deny_reason = DENY_INVALID;
        else if (action_law > 4'd8)                      deny_reason = DENY_BAD_LAW;
        else if (law_viol != 9'd0)                       deny_reason = DENY_LAW;
        else if (is_loopback && !loopback_req)           deny_reason = DENY_LOOPBACK;
        else if (!is_loopback && !sig_ok && !read_exempt) deny_reason = DENY_SIG;
        else if (action_law == 4'd7 && !congress_auth)   deny_reason = DENY_LAW7;
        else if (action_law == 4'd8 && act != 9'd8)      deny_reason = DENY_LAW8;
        else if (critical && !quorum_ok)                 deny_reason = DENY_QUORUM;
        else                                             deny_reason = DENY_NONE;
    end

    assign allow          = routable    && (deny_reason == DENY_NONE);
    assign loopback_allow = is_loopback && (deny_reason == DENY_NONE);
endmodule
