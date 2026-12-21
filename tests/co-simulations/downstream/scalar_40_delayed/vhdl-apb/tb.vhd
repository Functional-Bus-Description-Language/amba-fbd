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
  signal req : requester_out_t;
  signal com : completer_out_t;

  signal fifo : fifo_t;
  signal fifo_stb : std_logic;
  signal captured : sl_vector_2d_t(2 downto 0)(39 downto 0);
  signal write_idx : natural range 0 to captured'length := 0;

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

    fifo_o     => fifo,
    fifo_stb_o => fifo_stb,
    captured_i => captured
  );

  capture : process (clk) is
  begin
    if rising_edge(clk) then
      if fifo_stb = '1' then
        captured(write_idx) <= fifo.val;
        write_idx <= write_idx + 1;
      end if;
    end if;
  end process;

end architecture;
