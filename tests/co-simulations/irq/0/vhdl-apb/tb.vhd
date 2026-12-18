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
  signal alarm_trigger, unmasked_trigger, alarm, unmasked : std_logic;
  signal events_trigger, events : std_logic_vector(32 downto 0);
  signal alarm_cnt, unmasked_cnt : std_logic_vector(9 downto 0) := (others => '0');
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
      alarm_trigger_o(0) => alarm_trigger, alarm_i => alarm_trigger,
      events_trigger_o => events_trigger, events_i => events_trigger,
      unmasked_trigger_o(0) => unmasked_trigger, unmasked_i => unmasked_trigger,
      alarm_o => alarm, alarm_cnt_i => alarm_cnt,
      events_o => events, events_cnt_i => events_cnt,
      unmasked_o => unmasked, unmasked_cnt_i => unmasked_cnt
    );

  process (clk)
  begin
    if rising_edge(clk) then
      if alarm = '1' then
        alarm_cnt <= std_logic_vector(unsigned(alarm_cnt) + 1);
      end if;

      if unmasked = '1' then
        unmasked_cnt <= std_logic_vector(unsigned(unmasked_cnt) + 1);
      end if;

      for i in events'range loop
        if events(i) = '1' then
          events_cnt(i) <= std_logic_vector(unsigned(events_cnt(i)) + 1);
        end if;
      end loop;
    end if;
  end process;
end architecture;
