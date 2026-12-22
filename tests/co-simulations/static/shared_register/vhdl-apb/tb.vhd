library work;
  context work.cosim_context;


entity tb_cosim is
  generic(
    G_SW_GW_FIFO_PATH : string;
    G_GW_SW_FIFO_PATH : string
  );
end entity;


architecture test of tb_cosim is

  signal clk : std_logic := '0';
  signal req : requester_out_t;
  signal com : completer_out_t;

  signal cfg, flags : std_logic_vector(15 downto 0);

begin

  clk <= not clk after 0.5 ns;

  cosim : entity work.cosim_interface
    generic map (G_SW_GW_FIFO_PATH, G_GW_SW_FIFO_PATH)
    port map (clk, req, com);

  main : entity amba_fbd.Main
  port map (
    clk_i => clk,
    rst_i => '0',
    apb_coms_i(0) => req,
    apb_coms_o(0) => com,

    cfg_o => cfg,
    flags_o => flags,
    cfg_hi_i => cfg(15 downto 8),
    flags_hi_i => flags(15 downto 8)
  );

end architecture;
