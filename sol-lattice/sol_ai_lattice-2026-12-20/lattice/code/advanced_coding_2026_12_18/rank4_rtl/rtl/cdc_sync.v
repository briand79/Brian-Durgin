module sync2 (
    input wire clk,
    input wire rst_n,
    input wire d_async,
    output wire q_sync
);
    reg meta;
    reg sync_r;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            meta <= 1'b0;
            sync_r <= 1'b0;
        end else begin
            meta <= d_async;
            sync_r <= meta;
        end
    end
    assign q_sync = sync_r;
endmodule

module sync2_bus8 (
    input wire clk,
    input wire rst_n,
    input wire [7:0] d_async,
    output wire [7:0] q_sync
);
    reg [7:0] meta;
    reg [7:0] sync_r;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            meta <= 8'd0;
            sync_r <= 8'd0;
        end else begin
            meta <= d_async;
            sync_r <= meta;
        end
    end
    assign q_sync = sync_r;
endmodule

module reset_sync (
    input wire clk,
    input wire rst_n_async,
    output wire rst_n_sync
);
    reg [1:0] pipe;
    always @(posedge clk or negedge rst_n_async) begin
        if (!rst_n_async)
            pipe <= 2'b00;
        else
            pipe <= {pipe[0], 1'b1};
    end
    assign rst_n_sync = pipe[1];
endmodule

module sync_pulse (
    input wire src_clk,
    input wire src_rst_n,
    input wire src_pulse,
    input wire dst_clk,
    input wire dst_rst_n,
    output wire dst_pulse
);
    reg toggle;
    reg [2:0] dst_pipe;
    always @(posedge src_clk or negedge src_rst_n) begin
        if (!src_rst_n)
            toggle <= 1'b0;
        else if (src_pulse)
            toggle <= ~toggle;
        else
            toggle <= toggle;
    end
    always @(posedge dst_clk or negedge dst_rst_n) begin
        if (!dst_rst_n)
            dst_pipe <= 3'b000;
        else
            dst_pipe <= {dst_pipe[1:0], toggle};
    end
    assign dst_pulse = dst_pipe[2] ^ dst_pipe[1];
endmodule
