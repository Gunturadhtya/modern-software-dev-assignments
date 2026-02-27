{
  description = "CS146S Isolated Environment";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      
      # These are ONLY for the downloaded generic binaries
      pythonLibs = with pkgs; [
        stdenv.cc.cc.lib
        zlib
        openssl
      ];

      conda-wrapper = pkgs.writeShellScriptBin "conda" ''
        PRJ_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
        # We only set the path INSIDE this script, right before execution
        export LD_LIBRARY_PATH="${pkgs.lib.makeLibraryPath pythonLibs}:$LD_LIBRARY_PATH"
        export MAMBA_ROOT_PREFIX="$PRJ_ROOT/.mamba"
        
        exec ${pkgs.micromamba}/bin/micromamba run -p "$PRJ_ROOT/.mamba/envs/cs146s" "$@"
      '';
    in {
      devShells.${system}.default = pkgs.mkShell {
        packages = [ 
          pkgs.micromamba 
          pkgs.poetry 
          conda-wrapper 
        ];

        shellHook = ''
          PRJ_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
          export MAMBA_ROOT_PREFIX="$PRJ_ROOT/.mamba"
          
          # 1. Do NOT export LD_LIBRARY_PATH here! 
          # It breaks micromamba.
          
          ENV_PATH="$MAMBA_ROOT_PREFIX/envs/cs146s"
          if [ ! -d "$ENV_PATH" ]; then
            echo "Creating environment..."
            # Call micromamba directly so it uses its own clean environment
            ${pkgs.micromamba}/bin/micromamba create -p "$ENV_PATH" python=3.12 -y
          fi
          
          echo "Environment ready. Use 'conda <command>'"
        '';
      };
    };
}
