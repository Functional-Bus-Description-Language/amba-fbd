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

  signal cfg : std_logic_vector(99 downto 0);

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

    cfg_o => cfg
  );

  atomicity_guardian : process (clk) is
    variable expected : std_logic_vector(cfg'range) := (others => '0');
    variable buffered : std_logic_vector(95 downto 0);
    variable word : natural range 0 to 3 := 0;
  begin
    if rising_edge(clk) then
      -- The previous value must remain visible until the final word is written.
      assert cfg = expected
        report "cfg = " & to_hstring(cfg) & ", expected " & to_hstring(expected)
        severity failure;

      -- Sample each write once in the APB setup phase, starting after the ID.
      if req.selx = '1' and req.write = '1' and req.enable = '0' then
        assert req.addr = (word + 1) * 4
          report "unexpected configuration write address " & to_hstring(req.addr)
          severity failure;

        if word = 3 then
          expected := req.wdata(3 downto 0) & buffered;
          word := 0;
        else
          buffered(32 * word + 31 downto 32 * word) := req.wdata;
          word := word + 1;
        end if;
      end if;
    end if;
  end process;

end architecture;
