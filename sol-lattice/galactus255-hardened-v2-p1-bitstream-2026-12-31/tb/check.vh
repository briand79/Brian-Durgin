// shared self-check helpers (included inside each testbench module)
integer n_pass = 0, n_fail = 0;
task check(input cond, input [8*100-1:0] name);
begin
    if (cond === 1'b1) begin n_pass = n_pass + 1; $display("PASS %0s", name); end
    else begin n_fail = n_fail + 1; $display("FAIL %0s", name); end
end
endtask
