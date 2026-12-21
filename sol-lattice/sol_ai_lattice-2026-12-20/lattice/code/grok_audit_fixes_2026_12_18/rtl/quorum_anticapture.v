`timescale 1ns/1ps
module quorum_anticapture (
    input wire [10:0] votes,
    output wire [3:0] vote_count,
    output wire quorum_ok
);
    wire [1:0] b0 = votes[0]+votes[1]+votes[2];
    wire [1:0] b1 = votes[3]+votes[4]+votes[5];
    wire [1:0] b2 = votes[6]+votes[7]+votes[8];
    wire [1:0] b3 = votes[9]+votes[10];
    wire [2:0] span = (b0!=0)+(b1!=0)+(b2!=0)+(b3!=0);
    assign vote_count = b0+b1+b2+b3;
    assign quorum_ok = vote_count>=7 && span>=3 && b0<=2 && b1<=2 && b2<=2 && b3<=2;
endmodule
