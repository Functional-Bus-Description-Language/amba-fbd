library work;
  context work.cosim_context;

library amba_fbd;
  use amba_fbd.main_pkg.all;


entity tb_cosim is
  generic(
    G_SW_GW_FIFO_PATH : string;
    G_GW_SW_FIFO_PATH : string
  );
end entity;


architecture test of tb_cosim is

  signal clk : std_logic := '0';

  signal sts : sl_vector_2d_t(2 downto 0)(33 downto 0);

  signal req : requester_out_t;
  signal com : completer_out_t;

begin

   clk <= not clk after 0.5 ns;

  cosim : entity work.cosim_interface
    generic map (G_SW_GW_FIFO_PATH, G_GW_SW_FIFO_PATH)
    port map (clk, req, com);

  sts(0) <= std_logic_vector(S0(33 downto 0));
  sts(1) <= std_logic_vector(S1(33 downto 0));
  sts(2) <= std_logic_vector(S2(33 downto 0));


  main : entity amba_fbd.Main
  port map (
    clk_i => clk,
    rst_i => '0',

    apb_coms_i(0) => req,
    apb_coms_o(0) => com,

    sts_i => sts,
    wide_i => (0 => x"0123456789ABCDEF", 1 => x"FEDCBA9876543210")
  );

end architecture;
