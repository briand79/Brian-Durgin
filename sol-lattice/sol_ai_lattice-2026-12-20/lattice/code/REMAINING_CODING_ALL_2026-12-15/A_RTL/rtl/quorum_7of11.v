`timescale 1ns/1ps

module quorum_7of11 (
    input  wire [10:0] votes,
    input  wire [10:0] votes_n,
    input  wire        votes_par,
    output wire [3:0]  vote_count,
    output wire        encoding_ok,
    output wire        quorum_ok
);
    wire [3:0] count =
        {3'd0, votes[0]}  + {3'd0, votes[1]}  + {3'd0, votes[2]}  +
        {3'd0, votes[3]}  + {3'd0, votes[4]}  + {3'd0, votes[5]}  +
        {3'd0, votes[6]}  + {3'd0, votes[7]}  + {3'd0, votes[8]}  +
        {3'd0, votes[9]}  + {3'd0, votes[10]};

    assign vote_count  = count;
    assign encoding_ok = (votes_n == ~votes) && ((^votes ^ votes_par) == 1'b0);
    assign quorum_ok   = encoding_ok && (count >= 4'd7);
endmodule
