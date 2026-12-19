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

  signal add : add_t;
  signal add_stb : std_logic;

  signal results : sl_vector_2d_t(to_integer(apb.main_pkg.DEPTH) - 1 downto 0)(40 downto 0);
  signal write_idx : natural range 0 to results'length := 0;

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

    add_o     => add,
    add_stb_o => add_stb,

    results_i => results
  );


  capture : process (clk) is
  begin
    if rising_edge(clk) then
      if add_stb = '1' then
        results(write_idx) <= std_logic_vector(
          resize(unsigned(add.a), results(0)'length) +
          resize(unsigned(add.b), results(0)'length) +
          resize(unsigned(add.c), results(0)'length)
        );
        write_idx <= write_idx + 1;
      end if;
    end if;
  end process;

end architecture;
