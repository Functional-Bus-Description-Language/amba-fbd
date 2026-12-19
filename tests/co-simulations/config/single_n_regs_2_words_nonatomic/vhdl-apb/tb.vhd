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

  signal cfg : std_logic_vector(47 downto 0);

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

  check_word_updates : process (clk) is
    variable expected : std_logic_vector(cfg'range);
    variable written : boolean := false;
    variable word : natural range 0 to 1 := 0;
  begin
    if rising_edge(clk) then
      -- Each word must be visible before the next write.
      if written then
        assert cfg = expected
          report "cfg = " & to_hstring(cfg) & ", expected " & to_hstring(expected)
          severity failure;
      end if;

      if req.selx = '1' and req.write = '1' and req.enable = '0' then
        assert req.addr = (word + 1) * 4
          report "unexpected configuration write address " & to_hstring(req.addr)
          severity failure;

        -- The upper bits can be undefined before their first write.
        if word = 0 then
          expected := cfg(47 downto 32) & req.wdata;
          written := true;
          word := 1;
        else
          expected(47 downto 32) := req.wdata(15 downto 0);
          word := 0;
        end if;
      end if;
    end if;
  end process;

end architecture;
