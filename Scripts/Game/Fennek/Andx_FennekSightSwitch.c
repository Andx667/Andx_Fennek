//! The key for the optics steps over a sight the vehicle does not have, see Andx_FennekOptionsComponent
modded class SCR_CharacterControllerComponent
{
	//------------------------------------------------------------------------------------------------
	override void SetNextSights(int direction = 1)
	{
		super.SetNextSights(direction);

		if (Andx_FennekSightComponent.IsMissing(GetOwner()))
			super.SetNextSights(direction);
	}
}
