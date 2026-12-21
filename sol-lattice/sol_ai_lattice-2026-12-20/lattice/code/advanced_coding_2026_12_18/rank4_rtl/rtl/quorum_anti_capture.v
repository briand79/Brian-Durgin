module quorum_anti_capture (
    input wire [10:0] votes,
    input wire [10:0] votes_n,
    input wire votes_par,
    output wire [3:0] vote_count,
    output wire [1:0] bloc0_count,
    output wire [1:0] bloc1_count,
    output wire [1:0] bloc2_count,
    output wire [1:0] bloc3_count,
    output wire [2:0] bloc_span,
    output wire encoding_ok,
    output wire cap_ok,
    output wire quorum_ok
);
    assign bloc0_count = {1'b0, votes[0]} + {1'b0, votes[1]} + {1'b0, votes[2]};
    assign bloc1_count = {1'b0, votes[3]} + {1'b0, votes[4]} + {1'b0, votes[5]};
    assign bloc2_count = {1'b0, votes[6]} + {1'b0, votes[7]} + {1'b0, votes[8]};
    assign bloc3_count = {1'b0, votes[9]} + {1'b0, votes[10]};
    assign vote_count = {2'b00, bloc0_count} + {2'b00, bloc1_count} + {2'b00, bloc2_count} + {2'b00, bloc3_count};
    assign bloc_span = {2'b00, (bloc0_count != 2'd0)} + {2'b00, (bloc1_count != 2'd0)} + {2'b00, (bloc2_count != 2'd0)} + {2'b00, (bloc3_count != 2'd0)};
    assign encoding_ok = (votes_n == ~votes) && ((^votes ^ votes_par) == 1'b0);
    assign cap_ok = (bloc0_count <= 2'd2) && (bloc1_count <= 2'd2) && (bloc2_count <= 2'd2) && (bloc3_count <= 2'd2);
    assign quorum_ok = encoding_ok && cap_ok && (vote_count >= 4'd7) && (bloc_span >= 3'd3);
endmodule
