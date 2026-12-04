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

  signal c1 : std_logic_vector(18 downto 0);
  signal c2 : std_logic_vector(12 downto 0);
  signal c3 : std_logic_vector( 6 downto 0);
  signal p_out : p_out_t;
  signal p_in  : p_in_t;
  signal exit_cnt : unsigned(3 downto 0) := (others => '0');

  signal req : requester_out_t;
  signal com : completer_out_t;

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

    c1_o => c1,
    c2_o => c2,
    c3_o => c3,
    p_o  => p_out,
    p_i  => p_in,
    exit_cnt_i => std_logic_vector(exit_cnt)
  );


  p_in.r1 <= c1;
  p_in.r2 <= c2;
  p_in.r3 <= c3;


  exit_cnt_driver : process (clk) is
  begin
    if rising_edge(clk) then
      if p_out.exitt = '1' then
        exit_cnt <= exit_cnt + 1;
      end if;
    end if;
  end process;


  exitt_monitor : process (clk) is
    variable prev_exitt : std_logic := '0';
  begin
    if rising_edge(clk) then
      if prev_exitt = '1' and p_out.exitt = '1' then
        report "p_out.exitt asserted for more than one clock cycle"
          severity failure;
      end if;

      prev_exitt := p_out.exitt;
    end if;
  end process;


  call_monitor : process (clk) is
  begin
    if rising_edge(clk) then
      assert p_out.call = 'U' or p_out.call = '0'
        report "p_out.call shall not be asserted"
        severity failure;
    end if;
  end process;


end architecture;
