library work;
  context work.cosim_context;

entity tb_cosim is
  generic (
    G_SW_GW_FIFO_PATH : string;
    G_GW_SW_FIFO_PATH : string;
    COMBINATIONAL_IRQS : boolean := false
  );
end entity;


architecture test of tb_cosim is

  constant CLK_PERIOD : time := 10 ns;

  signal clk : std_logic := '0';
  signal req : requester_out_t;
  signal com : completer_out_t;
  signal events_trigger, events : std_logic_vector(32 downto 0);
  signal events_cnt : sl_vector_2d_t(32 downto 0)(9 downto 0) := (others => (others => '0'));

begin

  clk <= not clk after CLK_PERIOD / 2;

  cosim : entity work.cosim_interface
    generic map (G_SW_GW_FIFO_PATH, G_GW_SW_FIFO_PATH)
    port map (clk, req, com);

  main : entity amba_fbd.main
    generic map (COMBINATIONAL_IRQS => COMBINATIONAL_IRQS)
    port map (
      clk_i => clk, rst_i => '0',
      apb_coms_i(0) => req, apb_coms_o(0) => com,
      events_trigger_o => events_trigger, events_i => events_trigger,
      events_o => events, events_cnt_i => events_cnt
    );

  process (clk)
  begin
    if rising_edge(clk) then
      for i in events'range loop
        if events(i) = '1' then
          events_cnt(i) <= std_logic_vector(unsigned(events_cnt(i)) + 1);
        end if;
      end loop;
    end if;
  end process;
end architecture;
