`timescale 1ns/1ps

module tb_act_band_laws;
    integer checks, errors, a;
    reg [8:0] act;
    wire [2:0] band;
    wire is_sol, is_loopback, is_valid, routable;
    act_band_decode dec (.act(act), .band(band), .is_sol(is_sol),
        .is_loopback(is_loopback), .is_valid(is_valid), .routable(routable));

    reg [8:0] g_act, g_viol;
    reg [3:0] g_law;
    reg g_sig, g_cong, g_crit, g_quorum, g_ro, g_lb, g_stop;
    wire g_allow, g_lb_allow, g_sol, g_is_lb;
    wire [3:0] g_deny, g_top;
    wire [2:0] g_band;
    eight_laws_gate gate (.act(g_act), .law_viol(g_viol),
        .action_law(g_law), .sig_ok(g_sig), .congress_auth(g_cong),
        .critical(g_crit), .quorum_ok(g_quorum), .read_only(g_ro),
        .loopback_req(g_lb), .all_stop(g_stop), .allow(g_allow),
        .loopback_allow(g_lb_allow), .deny_reason(g_deny),
        .top_viol_law(g_top), .band(g_band), .is_sol(g_sol),
        .is_loopback(g_is_lb));

    function [2:0] exp_band(input integer x);
        begin
            if (x>=1 && x<=15) exp_band=3'd0;
            else if (x>=16 && x<=95) exp_band=3'd1;
            else if (x>=96 && x<=165) exp_band=3'd2;
            else if (x>=166 && x<=215) exp_band=3'd3;
            else if (x>=216 && x<=245) exp_band=3'd4;
            else if (x>=246 && x<=255) exp_band=3'd5;
            else exp_band=3'd7;
        end
    endfunction

    task gate_case(input [8:0] ac, input [8:0] viol, input [3:0] law,
                   input sig, input cong, input crit, input quorum,
                   input ro, input lb, input stop,
                   input exp_allow, input exp_lb, input [3:0] exp_deny);
        begin
            g_act=ac; g_viol=viol; g_law=law; g_sig=sig; g_cong=cong;
            g_crit=crit; g_quorum=quorum; g_ro=ro; g_lb=lb; g_stop=stop;
            #1; checks=checks+1;
            if (g_allow!==exp_allow || g_lb_allow!==exp_lb ||
                g_deny!==exp_deny) begin
                errors=errors+1;
                $display("FAIL gate act=%0d viol=%b law=%0d allow=%b/%b lb=%b/%b deny=%0d/%0d",
                    ac, viol, law, g_allow, exp_allow, g_lb_allow, exp_lb,
                    g_deny, exp_deny);
            end
        end
    endtask

    initial begin
        checks=0; errors=0;
        for (a=0; a<512; a=a+1) begin
            act=a[8:0]; #1; checks=checks+1;
            if (band!==exp_band(a) || is_sol!==(a==0) ||
                is_loopback!==(a==256) || is_valid!==(a<=256) ||
                routable!==(a>=1 && a<=255)) begin
                errors=errors+1;
                $display("FAIL decode act=%0d band=%0d", a, band);
            end
        end

        gate_case(9'd0,   0,0, 1,0,0,0,0,0,0, 0,0,4'd2);
        gate_case(9'd256, 0,0, 1,0,0,0,0,0,0, 0,0,4'd4);
        gate_case(9'd256, 0,0, 0,0,0,0,0,1,0, 0,1,4'd0);
        gate_case(9'd257, 0,0, 1,0,0,0,0,1,0, 0,0,4'd3);
        gate_case(9'd255, 0,0, 1,0,0,0,0,0,0, 1,0,4'd0);
        gate_case(9'd255, 0,0, 1,0,0,0,0,0,1, 0,0,4'd1);
        gate_case(9'd1,   0,0, 1,0,0,0,0,0,0, 1,0,4'd0);
        gate_case(9'd15,  0,0, 1,0,0,0,0,0,0, 1,0,4'd0);
        gate_case(9'd16,  0,0, 0,0,0,0,1,0,0, 1,0,4'd0);
        gate_case(9'd95,  0,0, 0,0,0,0,0,0,0, 0,0,4'd6);
        gate_case(9'd96,  0,0, 0,0,0,0,1,0,0, 0,0,4'd6);
        gate_case(9'd246, 0,0, 0,0,0,0,1,0,0, 1,0,4'd0);

        gate_case(9'd10, 9'b000000001, 3, 1,0,0,0,0,0,0, 0,0,4'd5);
        gate_case(9'd10, 9'b100000010, 8, 1,1,0,0,0,0,0, 0,0,4'd5);
        checks=checks+1;
        if (g_top!==4'd1) begin errors=errors+1; $display("FAIL top_viol=%0d exp 1", g_top); end
        gate_case(9'd10, 9'b111111111, 0, 1,0,0,0,0,0,0, 0,0,4'd5);
        checks=checks+1;
        if (g_top!==4'd0) begin errors=errors+1; $display("FAIL top_viol=%0d exp 0", g_top); end

        gate_case(9'd10, 0,7, 1,0,0,0,0,0,0, 0,0,4'd7);
        gate_case(9'd10, 0,7, 1,1,0,0,0,0,0, 1,0,4'd0);

        gate_case(9'd9, 0,8, 1,0,0,0,0,0,0, 0,0,4'd8);
        gate_case(9'd8, 0,8, 1,0,0,0,0,0,0, 1,0,4'd0);

        gate_case(9'd10, 0,2, 1,0,1,0,0,0,0, 0,0,4'd9);
        gate_case(9'd10, 0,2, 1,0,1,1,0,0,0, 1,0,4'd0);
        gate_case(9'd10, 0,2, 1,0,0,0,0,0,0, 1,0,4'd0);

        gate_case(9'd10, 0,9, 1,0,0,0,0,0,0, 0,0,4'd10);
        gate_case(9'd10, 0,15, 1,0,0,0,0,0,0, 0,0,4'd10);

        if (errors==0) $display("PASS tb_act_band_laws checks=%0d errors=0", checks);
        else $display("FAIL tb_act_band_laws checks=%0d errors=%0d", checks, errors);
        $finish;
    end
endmodule
