module tb_cdc_reset;
    reg clk;
    reg rst_n;
    reg d_async;
    wire q_sync;
    reg [7:0] bus_async;
    wire [7:0] bus_sync;
    reg rst_n_async;
    wire rst_n_sync;
    reg src_clk;
    reg src_rst_n;
    reg src_pulse;
    reg dst_clk;
    reg dst_rst_n;
    wire dst_pulse;
    integer checked;
    integer failures;
    integer i;
    integer pulse_count;
    integer fd;
    sync2 dut (.clk(clk), .rst_n(rst_n), .d_async(d_async), .q_sync(q_sync));
    sync2_bus8 dut_bus (.clk(clk), .rst_n(rst_n), .d_async(bus_async), .q_sync(bus_sync));
    reset_sync dut_reset (.clk(clk), .rst_n_async(rst_n_async), .rst_n_sync(rst_n_sync));
    sync_pulse dut_pulse (.src_clk(src_clk), .src_rst_n(src_rst_n), .src_pulse(src_pulse), .dst_clk(dst_clk), .dst_rst_n(dst_rst_n), .dst_pulse(dst_pulse));
    task tick;
        begin
            #5 clk = 1'b1;
            #5 clk = 1'b0;
            #1;
        end
    endtask
    initial begin
        clk = 1'b0;
        rst_n = 1'b0;
        d_async = 1'b0;
        bus_async = 8'd0;
        rst_n_async = 1'b0;
        src_clk = 1'b0;
        src_rst_n = 1'b0;
        src_pulse = 1'b0;
        dst_clk = 1'b0;
        dst_rst_n = 1'b0;
        checked = 0;
        failures = 0;
        pulse_count = 0;
        #2;
        checked = checked + 1;
        if (q_sync !== 1'b0 || bus_sync !== 8'd0 || rst_n_sync !== 1'b0)
            failures = failures + 1;
        rst_n = 1'b1;
        d_async = 1'b1;
        bus_async = 8'hA5;
        tick;
        checked = checked + 1;
        if (q_sync !== 1'b0 || bus_sync !== 8'd0)
            failures = failures + 1;
        tick;
        checked = checked + 1;
        if (q_sync !== 1'b1 || bus_sync !== 8'hA5)
            failures = failures + 1;
        d_async = 1'b0;
        bus_async = 8'h3C;
        tick;
        checked = checked + 1;
        if (q_sync !== 1'b1 || bus_sync !== 8'hA5)
            failures = failures + 1;
        tick;
        checked = checked + 1;
        if (q_sync !== 1'b0 || bus_sync !== 8'h3C)
            failures = failures + 1;
        for (i = 0; i < 16; i = i + 1) begin
            d_async = i[0];
            bus_async = i[7:0] ^ 8'h5A;
            tick;
            tick;
            checked = checked + 1;
            if (q_sync !== i[0] || bus_sync !== (i[7:0] ^ 8'h5A))
                failures = failures + 1;
        end
        rst_n = 1'b0;
        #1;
        checked = checked + 1;
        if (q_sync !== 1'b0 || bus_sync !== 8'd0)
            failures = failures + 1;
        rst_n = 1'b1;
        rst_n_async = 1'b0;
        #1;
        checked = checked + 1;
        if (rst_n_sync !== 1'b0)
            failures = failures + 1;
        rst_n_async = 1'b1;
        #1;
        checked = checked + 1;
        if (rst_n_sync !== 1'b0)
            failures = failures + 1;
        tick;
        checked = checked + 1;
        if (rst_n_sync !== 1'b0)
            failures = failures + 1;
        tick;
        checked = checked + 1;
        if (rst_n_sync !== 1'b1)
            failures = failures + 1;
        rst_n_async = 1'b0;
        #1;
        checked = checked + 1;
        if (rst_n_sync !== 1'b0)
            failures = failures + 1;
        rst_n_async = 1'b1;
        tick;
        tick;
        checked = checked + 1;
        if (rst_n_sync !== 1'b1)
            failures = failures + 1;
        src_rst_n = 1'b1;
        dst_rst_n = 1'b1;
        #3 src_clk = 1'b1;
        #3 src_clk = 1'b0;
        src_pulse = 1'b1;
        #3 src_clk = 1'b1;
        #3 src_clk = 1'b0;
        src_pulse = 1'b0;
        for (i = 0; i < 6; i = i + 1) begin
            #4 dst_clk = 1'b1;
            #1;
            if (dst_pulse)
                pulse_count = pulse_count + 1;
            #3 dst_clk = 1'b0;
        end
        checked = checked + 1;
        if (pulse_count !== 1)
            failures = failures + 1;
        src_pulse = 1'b1;
        #3 src_clk = 1'b1;
        #3 src_clk = 1'b0;
        src_pulse = 1'b0;
        pulse_count = 0;
        for (i = 0; i < 6; i = i + 1) begin
            #4 dst_clk = 1'b1;
            #1;
            if (dst_pulse)
                pulse_count = pulse_count + 1;
            #3 dst_clk = 1'b0;
        end
        checked = checked + 1;
        if (pulse_count !== 1)
            failures = failures + 1;
        fd = $fopen("build/tb_cdc_reset.txt", "w");
        $fwrite(fd, "checked=%0d failures=%0d\n", checked, failures);
        $fclose(fd);
        if (failures == 0)
            $finish_and_return(0);
        else
            $finish_and_return(1);
    end
endmodule
