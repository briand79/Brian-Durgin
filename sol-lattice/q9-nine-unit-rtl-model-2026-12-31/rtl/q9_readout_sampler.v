// q9_readout_sampler.v
// Readout confusion model from chip_complete.py (readout_confusion,
// sigma = 0.35): P(measured | true) is proportional to
// exp(-d^2 / (2 sigma^2)) where d is the circular distance on the
// nine-state ring, normalised per true state. The Python assignment
// fidelity of the model is 0.9673425815154972.
// The sampler is an inverse-CDF lookup: the cumulative probabilities of
// the Python model are stored below as unsigned Q0.32 thresholds
// (round(cumulative * 2^32), final entry forced to 0xffffffff), and a
// 32-bit uniform input selects the first measured state whose cumulative
// threshold exceeds it. The uniform input is supplied by the caller, so
// a testbench and the Python model can be driven with identical seeds
// and uniforms. Simulation model only.
`timescale 1ns/1ps
module q9_readout_sampler (
    input  wire [3:0]  true_state,
    input  wire [31:0] uniform,
    output reg  [3:0]  measured
);
    function [31:0] cum_threshold;
        input [3:0] t;
        input [3:0] m;
        begin
            case (t)
                4'd0: case (m)
                    4'd0: cum_threshold = 32'hf7a3c370;
                    4'd1: cum_threshold = 32'hfbd1e067;
                    4'd2: cum_threshold = 32'hfbd1e1b8;
                    4'd3: cum_threshold = 32'hfbd1e1b8;
                    4'd4: cum_threshold = 32'hfbd1e1b8;
                    4'd5: cum_threshold = 32'hfbd1e1b8;
                    4'd6: cum_threshold = 32'hfbd1e1b8;
                    4'd7: cum_threshold = 32'hfbd1e309;
                    default: cum_threshold = 32'hffffffff;
                endcase
                4'd1: case (m)
                    4'd0: cum_threshold = 32'h042e1cf7;
                    4'd1: cum_threshold = 32'hfbd1e067;
                    4'd2: cum_threshold = 32'hfffffd5d;
                    4'd3: cum_threshold = 32'hfffffeaf;
                    4'd4: cum_threshold = 32'hfffffeaf;
                    4'd5: cum_threshold = 32'hfffffeaf;
                    4'd6: cum_threshold = 32'hfffffeaf;
                    4'd7: cum_threshold = 32'hfffffeaf;
                    default: cum_threshold = 32'hffffffff;
                endcase
                4'd2: case (m)
                    4'd0: cum_threshold = 32'h00000151;
                    4'd1: cum_threshold = 32'h042e1e48;
                    4'd2: cum_threshold = 32'hfbd1e1b8;
                    4'd3: cum_threshold = 32'hfffffeaf;
                    4'd4: cum_threshold = 32'hffffffff;
                    4'd5: cum_threshold = 32'hffffffff;
                    4'd6: cum_threshold = 32'hffffffff;
                    4'd7: cum_threshold = 32'hffffffff;
                    default: cum_threshold = 32'hffffffff;
                endcase
                4'd3: case (m)
                    4'd0: cum_threshold = 32'h00000000;
                    4'd1: cum_threshold = 32'h00000151;
                    4'd2: cum_threshold = 32'h042e1e48;
                    4'd3: cum_threshold = 32'hfbd1e1b8;
                    4'd4: cum_threshold = 32'hfffffeaf;
                    4'd5: cum_threshold = 32'hffffffff;
                    4'd6: cum_threshold = 32'hffffffff;
                    4'd7: cum_threshold = 32'hffffffff;
                    default: cum_threshold = 32'hffffffff;
                endcase
                4'd4: case (m)
                    4'd0: cum_threshold = 32'h00000000;
                    4'd1: cum_threshold = 32'h00000000;
                    4'd2: cum_threshold = 32'h00000151;
                    4'd3: cum_threshold = 32'h042e1e48;
                    4'd4: cum_threshold = 32'hfbd1e1b8;
                    4'd5: cum_threshold = 32'hfffffeaf;
                    4'd6: cum_threshold = 32'hffffffff;
                    4'd7: cum_threshold = 32'hffffffff;
                    default: cum_threshold = 32'hffffffff;
                endcase
                4'd5: case (m)
                    4'd0: cum_threshold = 32'h00000000;
                    4'd1: cum_threshold = 32'h00000000;
                    4'd2: cum_threshold = 32'h00000000;
                    4'd3: cum_threshold = 32'h00000151;
                    4'd4: cum_threshold = 32'h042e1e48;
                    4'd5: cum_threshold = 32'hfbd1e1b8;
                    4'd6: cum_threshold = 32'hfffffeaf;
                    4'd7: cum_threshold = 32'hffffffff;
                    default: cum_threshold = 32'hffffffff;
                endcase
                4'd6: case (m)
                    4'd0: cum_threshold = 32'h00000000;
                    4'd1: cum_threshold = 32'h00000000;
                    4'd2: cum_threshold = 32'h00000000;
                    4'd3: cum_threshold = 32'h00000000;
                    4'd4: cum_threshold = 32'h00000151;
                    4'd5: cum_threshold = 32'h042e1e48;
                    4'd6: cum_threshold = 32'hfbd1e1b8;
                    4'd7: cum_threshold = 32'hfffffeaf;
                    default: cum_threshold = 32'hffffffff;
                endcase
                4'd7: case (m)
                    4'd0: cum_threshold = 32'h00000151;
                    4'd1: cum_threshold = 32'h00000151;
                    4'd2: cum_threshold = 32'h00000151;
                    4'd3: cum_threshold = 32'h00000151;
                    4'd4: cum_threshold = 32'h00000151;
                    4'd5: cum_threshold = 32'h000002a3;
                    4'd6: cum_threshold = 32'h042e1f99;
                    4'd7: cum_threshold = 32'hfbd1e309;
                    default: cum_threshold = 32'hffffffff;
                endcase
                default: case (m)
                    4'd0: cum_threshold = 32'h042e1cf7;
                    4'd1: cum_threshold = 32'h042e1e48;
                    4'd2: cum_threshold = 32'h042e1e48;
                    4'd3: cum_threshold = 32'h042e1e48;
                    4'd4: cum_threshold = 32'h042e1e48;
                    4'd5: cum_threshold = 32'h042e1e48;
                    4'd6: cum_threshold = 32'h042e1f99;
                    4'd7: cum_threshold = 32'h085c3c90;
                    default: cum_threshold = 32'hffffffff;
                endcase
            endcase
        end
    endfunction

    integer m;
    reg found;
    always @* begin
        measured = 4'd8;
        found = 1'b0;
        for (m = 0; m < 9; m = m + 1) begin
            if (!found && (uniform < cum_threshold(true_state, m[3:0]))) begin
                measured = m[3:0];
                found = 1'b1;
            end
        end
    end
endmodule
